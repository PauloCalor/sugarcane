# src/sugarcane_agents/tools/market_analysis_tool.py
import pandas as pd
import numpy as np
from scipy.stats import linregress
from typing import Dict, Any, List, Union, Optional
import logging
from datetime import timedelta
from crewai.tools import tool

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("Market Analysis Tool")
def market_analysis_tool(
    df_precos_data: Union[pd.DataFrame, List[Dict[str, Any]], Dict[str, Any]],
    df_noticias_data: Optional[Union[pd.DataFrame,
                                     List[Dict[str, Any]], Dict[str, Any]]] = None,
    dias_projecao: int = 30
) -> Dict[str, Any]:
    """
    Ferramenta abrangente que executa uma análise de mercado para commodities (ex: Açúcar, Etanol).
    Requer um DataFrame (ou estrutura convertível) com histórico de preços ('data', 'commodity', 'preco_nacional', opcional 'preco_internacional').
    Opcionalmente, aceita um DataFrame (ou estrutura convertível) de notícias ('data', 'commodity', 'noticia', 'impacto_potencial').

    Para cada commodity encontrada nos dados de preços, a ferramenta realiza:
    1.  Estatísticas Descritivas: Preço atual, médio, mínimo, máximo e variação no período.
    2.  Correlação: Se disponível, correlação entre preço nacional e internacional.
    3.  Análise de Tendência: Direção (alta/baixa) baseada em médias móveis de 7 e 30 dias.
    4.  Análise de Sazonalidade: Identifica meses de pico e vale de preços médios.
    5.  Projeção de Preços: Projeção linear simples para os próximos 'dias_projecao'.
    6.  Impacto de Notícias: Lista notícias relevantes para a commodity, se fornecidas.

    Args:
        df_precos_data (Union[pd.DataFrame, List[Dict[str, Any]], Dict[str, Any]]):
            Dados de preços. Se DataFrame, deve conter 'data', 'commodity', 'preco_nacional'.
            'preco_internacional' é opcional. Se lista de dicts, cada dict é uma linha.
        df_noticias_data (Optional[Union[pd.DataFrame, List[Dict[str, Any]], Dict[str, Any]]]):
            Dados de notícias. Se DataFrame, deve conter 'data', 'commodity', 'noticia', 'impacto_potencial'.
            Se lista de dicts, cada dict é uma linha. Default: None (nenhuma notícia processada).
        dias_projecao (int): Número de dias para a projeção de preços. Default: 30.

    Returns:
        Dict[str, Any]: Um dicionário contendo o status da operação ("sucesso" ou "erro"),
                        uma mensagem, e um dicionário aninhado 'analises_por_commodity'
                        com os resultados detalhados para cada commodity analisada.
    """
    tool_logger.info(
        f"Iniciando análise de mercado. Dias para projeção: {dias_projecao}.")

    # --- Validação e Conversão dos Inputs ---
    def _convert_to_dataframe(data_input: Union[pd.DataFrame, List[Dict[str, Any]], Dict[str, Any]], name: str) -> Union[pd.DataFrame, str]:
        if data_input is None:  # Se df_noticias_data for None, retorna um DF vazio padronizado
            if name == "df_noticias":
                return pd.DataFrame(columns=['data', 'commodity', 'noticia', 'impacto_potencial'])
            # df_precos_data não pode ser None
            return f"Input '{name}' não pode ser None."

        if isinstance(data_input, pd.DataFrame):
            return data_input.copy()  # Trabalhar com cópia
        try:
            df = pd.DataFrame(data_input)
            if df.empty and data_input:  # Se a conversão resultou em DF vazio mas input não era
                tool_logger.warning(
                    f"DataFrame '{name}' ficou vazio após conversão de dados não vazios. Verifique o formato.")
            return df
        except Exception as e:
            return f"Erro ao converter '{name}' para DataFrame: {e}"

    df_precos = _convert_to_dataframe(df_precos_data, "df_precos")
    if isinstance(df_precos, str):  # Erro na conversão
        tool_logger.error(df_precos)
        return {"status": "erro_input_precos", "message": f"Erro Crítico: {df_precos}"}
    if df_precos.empty:
        msg = "DataFrame de preços está vazio após processamento inicial. Análise não pode prosseguir."
        tool_logger.error(msg)
        return {"status": "erro_precos_vazio", "message": f"Erro Crítico: {msg}"}

    df_noticias = _convert_to_dataframe(df_noticias_data, "df_noticias")
    if isinstance(df_noticias, str):  # Erro na conversão
        tool_logger.error(df_noticias)
        # Considerar se isso é um erro crítico ou apenas um aviso que a análise de notícias será pulada
        return {"status": "erro_input_noticias", "message": f"Erro Crítico: {df_noticias}"}

    # --- Validação de Colunas Essenciais ---
    colunas_precos_obrigatorias = ['data', 'commodity', 'preco_nacional']
    for col in colunas_precos_obrigatorias:
        if col not in df_precos.columns:
            msg = f"Coluna obrigatória '{col}' não encontrada no DataFrame de preços."
            tool_logger.error(msg)
            return {"status": "erro_colunas_precos", "message": f"Erro Crítico: {msg}"}

    if not df_noticias.empty:
        colunas_noticias_obrigatorias = [
            'data', 'commodity', 'noticia', 'impacto_potencial']
        for col in colunas_noticias_obrigatorias:
            if col not in df_noticias.columns:
                msg = f"Coluna obrigatória '{col}' não encontrada no DataFrame de notícias. A análise de impacto de notícias pode ser afetada."
                # Aviso, pois pode prosseguir sem isso para outras análises
                tool_logger.warning(msg)
                # Ou pode optar por retornar erro se df_noticias foi fornecido mas está malformado.
                # Por ora, continua.
                break

    try:
        resultados_finais: Dict[str, Any] = {"analises_por_commodity": {}}

        df_precos['data'] = pd.to_datetime(df_precos['data'], errors='coerce')
        # Remove linhas onde data ou preco_nacional é NaT/NaN
        df_precos = df_precos.dropna(subset=['data', 'preco_nacional'])
        if df_precos.empty:
            msg = "DataFrame de preços ficou vazio após tratamento de datas ou NaNs em 'preco_nacional'."
            tool_logger.error(msg)
            return {"status": "erro_precos_invalidos", "message": f"Erro Crítico: {msg}"}

        if not df_noticias.empty and 'data' in df_noticias.columns:
            df_noticias['data'] = pd.to_datetime(
                df_noticias['data'], errors='coerce')
            df_noticias = df_noticias.dropna(subset=['data'])

        for commodity_name in df_precos['commodity'].unique():
            tool_logger.info(f"Analisando commodity: {commodity_name}")
            df_commodity = df_precos[df_precos['commodity']
                                     == commodity_name].copy()
            df_commodity = df_commodity.sort_values(by='data').reset_index(
                drop=True)  # Garante ordenação temporal

            # Precisa de pelo menos 2 pontos para algumas análises
            if df_commodity.empty or len(df_commodity) < 2:
                tool_logger.warning(
                    f"Dados insuficientes para análise detalhada da commodity '{commodity_name}'. Pulando.")
                resultados_finais["analises_por_commodity"][commodity_name] = {
                    "status": "dados_insuficientes", "message": "Menos de 2 pontos de dados válidos."}
                continue

            resultado_commodity: Dict[str, Any] = {}

            # Estatísticas descritivas
            # Garantir que há dados antes de acessar iloc[-1] ou iloc[0]
            preco_atual = df_commodity['preco_nacional'].iloc[-1] if not df_commodity.empty else None
            preco_primeiro = df_commodity['preco_nacional'].iloc[0] if not df_commodity.empty else None

            if preco_atual is not None and preco_primeiro is not None:
                variacao_abs = preco_atual - preco_primeiro
                variacao_pct = (variacao_abs / preco_primeiro *
                                100) if preco_primeiro != 0 else 0.0
            else:
                variacao_abs, variacao_pct = None, None

            resultado_commodity["estatisticas_descritivas"] = {
                "preco_nacional_atual": round(preco_atual, 2) if preco_atual is not None else "N/A",
                "preco_nacional_medio_periodo": round(df_commodity['preco_nacional'].mean(), 2),
                "preco_nacional_min_periodo": round(df_commodity['preco_nacional'].min(), 2),
                "preco_nacional_max_periodo": round(df_commodity['preco_nacional'].max(), 2),
                "variacao_absoluta_no_periodo": round(variacao_abs, 2) if variacao_abs is not None else "N/A",
                "variacao_percentual_no_periodo": round(variacao_pct, 2) if variacao_pct is not None else "N/A",
                "periodo_analisado_dias": (df_commodity['data'].max() - df_commodity['data'].min()).days if not df_commodity.empty else 0,
                "registros_periodo": len(df_commodity)
            }

            # Correlação com preço internacional
            if 'preco_internacional' in df_commodity.columns and df_commodity['preco_internacional'].notna().sum() > 1:
                correlacao = df_commodity['preco_nacional'].corr(
                    df_commodity['preco_internacional'])
                resultado_commodity["correlacao_preco_internacional"] = round(
                    correlacao, 3) if pd.notna(correlacao) else "N/A (dados insuficientes para correlação)"
            else:
                resultado_commodity[
                    "correlacao_preco_internacional"] = "N/A (coluna 'preco_internacional' ausente ou com dados insuficientes)"

            # Tendência - Médias móveis
            if len(df_commodity) >= 30:  # Mínimo para MM30
                df_commodity.loc[:, 'mm7'] = df_commodity['preco_nacional'].rolling(
                    window=7, min_periods=1).mean()
                df_commodity.loc[:, 'mm30'] = df_commodity['preco_nacional'].rolling(
                    window=30, min_periods=1).mean()
                # Garantir que os últimos valores não sejam NaN se min_periods for usado
                mm7_ultimo = df_commodity['mm7'].iloc[-1]
                mm30_ultimo = df_commodity['mm30'].iloc[-1]

                if pd.notna(mm7_ultimo) and pd.notna(mm30_ultimo):
                    direcao = "ALTA" if mm7_ultimo > mm30_ultimo else (
                        "BAIXA" if mm7_ultimo < mm30_ultimo else "ESTÁVEL")
                    resultado_commodity["analise_tendencia_mm"] = {
                        "direcao_curto_prazo_vs_longo_prazo": direcao,
                        "media_movel_7dias_ultima": round(mm7_ultimo, 2),
                        "media_movel_30dias_ultima": round(mm30_ultimo, 2),
                    }
                else:
                    resultado_commodity["analise_tendencia_mm"] = "Dados insuficientes para cálculo completo das médias móveis."
            else:
                resultado_commodity[
                    "analise_tendencia_mm"] = "Dados insuficientes para análise de tendência com médias móveis (mínimo 30 dias)."

            # Sazonalidade (se houver dados suficientes)
            if len(df_commodity) >= 30:  # Arbitrário, mas mais dados ajudam
                df_commodity.loc[:, 'mes'] = df_commodity['data'].dt.month
                precos_mensais = df_commodity.groupby(
                    'mes')['preco_nacional'].mean().reset_index()
                if not precos_mensais.empty:
                    mes_pico_idx = precos_mensais['preco_nacional'].idxmax()
                    mes_vale_idx = precos_mensais['preco_nacional'].idxmin()
                    mes_pico_info = precos_mensais.loc[mes_pico_idx]
                    mes_vale_info = precos_mensais.loc[mes_vale_idx]
                    resultado_commodity["analise_sazonalidade_media_mensal"] = {
                        "mes_pico_preco_medio": int(mes_pico_info['mes']),
                        "preco_medio_no_mes_pico": round(mes_pico_info['preco_nacional'], 2),
                        "mes_vale_preco_medio": int(mes_vale_info['mes']),
                        "preco_medio_no_mes_vale": round(mes_vale_info['preco_nacional'], 2),
                    }
                else:
                    resultado_commodity["analise_sazonalidade_media_mensal"] = "Não foi possível calcular a sazonalidade média mensal."
            else:
                resultado_commodity["analise_sazonalidade_media_mensal"] = "Dados insuficientes para análise de sazonalidade."

            # Projeção linear simples (apenas se houver variabilidade nos dados)
            if len(df_commodity) >= 2 and df_commodity['preco_nacional'].nunique() > 1:
                df_commodity.loc[:, 'time_index'] = np.arange(
                    len(df_commodity))
                try:
                    slope, intercept, r_value, p_value, std_err = linregress(
                        df_commodity['time_index'], df_commodity['preco_nacional'])

                    # Projeta para os próximos 'dias_projecao'
                    ultimo_time_index = df_commodity['time_index'].iloc[-1]
                    indices_futuros = np.arange(
                        ultimo_time_index + 1, ultimo_time_index + 1 + dias_projecao)
                    precos_proj = intercept + slope * indices_futuros

                    ultima_data_real = df_commodity['data'].iloc[-1]
                    datas_proj = [(ultima_data_real + timedelta(days=int(i + 1))
                                   ).strftime('%Y-%m-%d') for i in range(dias_projecao)]

                    resultado_commodity["projecao_precos_linear_simples"] = {
                        "datas_projetadas": datas_proj,
                        "precos_projetados": [round(p, 2) for p in precos_proj.tolist()],
                        "tendencia_linear_coef_angular_slope": round(slope, 4),
                        "tendencia_linear_r_quadrado": round(r_value**2, 4),
                        "tendencia_linear_p_valor": round(p_value, 4)
                    }
                # Captura erro se, por exemplo, x e y tiverem tamanhos diferentes (improvável aqui) ou outros
                except ValueError as ve_linreg:
                    tool_logger.warning(
                        f"Não foi possível calcular a regressão linear para {commodity_name}: {ve_linreg}")
                    resultado_commodity[
                        "projecao_precos_linear_simples"] = f"Não aplicável ou erro no cálculo: {ve_linreg}"

            else:
                resultado_commodity["projecao_precos_linear_simples"] = "Dados insuficientes ou sem variabilidade para projeção linear."

            # Impacto de notícias (simples)
            impacto_noticias_filtradas = []
            if not df_noticias.empty and 'commodity' in df_noticias.columns and 'data' in df_noticias.columns:
                noticias_commodity = df_noticias[df_noticias['commodity'].astype(
                    str).str.lower() == str(commodity_name).lower()]
                if not noticias_commodity.empty:
                    # Filtrar notícias dentro do período dos preços analisados para relevância contextual
                    min_data_preco = df_commodity['data'].min()
                    max_data_preco = df_commodity['data'].max()
                    noticias_relevantes = noticias_commodity[
                        (noticias_commodity['data'] >= min_data_preco) &
                        (noticias_commodity['data'] <= max_data_preco)
                    ].sort_values(by='data', ascending=False)

                    # Limita a 5 notícias mais recentes no período
                    for _, row in noticias_relevantes.head(5).iterrows():
                        impacto_noticias_filtradas.append({
                            "data_noticia": row['data'].strftime('%Y-%m-%d') if pd.notna(row['data']) else "N/A",
                            # Usar .get() para segurança
                            "titulo_noticia": row.get('noticia', "N/A"),
                            "impacto_potencial_declarado": row.get('impacto_potencial', "N/A")
                        })
            resultado_commodity["resumo_impacto_noticias_recentes"] = impacto_noticias_filtradas if impacto_noticias_filtradas else "Nenhuma notícia relevante encontrada para o período e commodity."

            resultados_finais["analises_por_commodity"][commodity_name] = resultado_commodity

        tool_logger.info(
            "Análise de mercado concluída com sucesso para todas as commodities processadas.")
        return {"status": "sucesso", "message": "Análise de mercado concluída.", "resultados": resultados_finais}

    except Exception as e:
        tool_logger.error(
            f"Erro crítico durante a análise de mercado: {e}", exc_info=True)
        return {"status": "erro_inesperado_analise", "message": f"Erro Crítico durante a análise de mercado: {str(e)}"}
