# src/sugarcane_agents/tools/market_plotting_tool.py
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import logging
from typing import List, Dict, Any, Union, Optional
from pathlib import Path
from matplotlib.ticker import FuncFormatter
from crewai.tools import tool
from scipy.stats import linregress

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("Market Data Plotting Tool")
def market_plotting_tool(
    df_precos_data: Union[pd.DataFrame, List[Dict[str, Any]], Dict[str, Any]],
    resultados_analise_mercado: Optional[Dict[str, Any]] = None,
    output_dir: str = "data/relatorios/mercado/visualizacoes",
    plots_a_gerar: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Gera e salva um conjunto de visualizações gráficas padrão baseadas em dados de mercado de preços
    (Açúcar e Etanol) e, opcionalmente, em resultados de análises pré-processadas.

    Tipos de Plots Gerados (controlados por 'plots_a_gerar'):
    1.  'evolucao': Evolução dos preços nacionais normalizados (Base 100) para cada commodity.
    2.  'sazonalidade': Preços médios mensais para cada commodity (requer 'resultados_analise_mercado').
    3.  'correlacao': Scatter plot da correlação entre os preços nacionais de Açúcar vs. Etanol com linha de tendência.
    4.  'projecao': Gráfico de preços históricos com projeções futuras e intervalo de confiança (requer 'resultados_analise_mercado').
    5.  'volatilidade': Volatilidade anualizada dos preços (baseada no desvio padrão móvel de 30 dias das variações percentuais).

    Args:
        df_precos_data (Union[pd.DataFrame, List[Dict[str, Any]], Dict[str, Any]]):
            Dados de preços. Se DataFrame, deve conter 'data', 'commodity', 'preco_nacional'.
            Se lista de dicts, cada dict é uma linha.
        resultados_analise_mercado (Optional[Dict[str, Any]]):
            Dicionário contendo resultados pré-calculados pela 'MarketAnalysisTool',
            especificamente as chaves 'commodities.COMMODITY.analise_sazonalidade.precos_medios_mensais'
            e 'commodities.COMMODITY.projecao_precos_linear_simples' (ou o nome exato usado na sua analysis_tool)
            para os plots de sazonalidade e projeção. Default: None.
        output_dir (str): Diretório base onde os arquivos de imagem dos plots (PNG) serão salvos.
                          Default: "data/relatorios/mercado/visualizacoes".
        plots_a_gerar (Optional[List[str]]): Lista opcional especificando quais plots gerar.
                                            Opções: ["evolucao", "sazonalidade", "correlacao", "projecao", "volatilidade"].
                                            Se None, todos os plots serão gerados.

    Returns:
        Dict[str, Any]: Um dicionário contendo o status da operação ("sucesso" ou "erro"),
                        uma mensagem descritiva, e uma lista 'plots_gerados_info' com detalhes
                        de cada plot gerado (tipo, descrição, caminho do arquivo).
    """
    tool_logger.info(
        f"Iniciando geração de visualizações de mercado. Outputs em: {output_dir}")

    # --- Validação e Conversão dos Inputs ---
    if df_precos_data is None:
        msg = "Input 'df_precos_data' não pode ser Nulo."
        tool_logger.error(msg)
        return {"status": "erro_input_invalido", "message": f"Erro Crítico: {msg}", "plots_gerados_info": []}

    try:
        if not isinstance(df_precos_data, pd.DataFrame):
            df_precos = pd.DataFrame(df_precos_data)
        else:
            df_precos = df_precos_data.copy()

        if df_precos.empty:
            msg = "DataFrame de preços ('df_precos_data') está vazio. Nenhum plot será gerado."
            tool_logger.warning(msg)
            return {"status": "aviso_dataframe_vazio", "message": msg, "plots_gerados_info": []}

        # Pré-processamento essencial do DataFrame de preços
        if 'data' not in df_precos.columns or 'commodity' not in df_precos.columns or 'preco_nacional' not in df_precos.columns:
            msg = "DataFrame de preços deve conter as colunas 'data', 'commodity', e 'preco_nacional'."
            tool_logger.error(msg)
            return {"status": "erro_colunas_faltando", "message": f"Erro Crítico: {msg}", "plots_gerados_info": []}

        df_precos['data'] = pd.to_datetime(df_precos['data'], errors='coerce')
        # Remove linhas onde data ou preco_nacional é NaT/NaN
        df_precos = df_precos.dropna(subset=['data', 'preco_nacional'])
        if df_precos.empty:
            msg = "DataFrame de preços ficou vazio após tratamento de datas ou NaNs em 'preco_nacional'."
            tool_logger.error(msg)
            return {"status": "erro_precos_invalidos", "message": f"Erro Crítico: {msg}", "plots_gerados_info": []}

    except ValueError as ve:
        msg = f"Erro ao converter 'df_precos_data' para DataFrame: {ve}. Verifique o formato."
        tool_logger.error(msg, exc_info=True)
        return {"status": "erro_conversao_dataframe", "message": f"Erro Crítico: {msg}", "plots_gerados_info": []}
    except Exception as e_df:
        msg = f"Erro inesperado ao processar 'df_precos_data': {e_df}."
        tool_logger.error(msg, exc_info=True)
        return {"status": "erro_inesperado_dataframe", "message": f"Erro Crítico: {msg}", "plots_gerados_info": []}

    try:
        output_path_obj = Path(output_dir)
        output_path_obj.mkdir(parents=True, exist_ok=True)

        if plots_a_gerar is None:  # Se não especificado, gera todos
            plots_a_gerar = ["evolucao", "sazonalidade",
                             "correlacao", "projecao", "volatilidade"]

        # Para armazenar info dos plots
        plots_gerados_info_list: List[Dict[str, Any]] = []

        # Função auxiliar para plotar e salvar (similar à sua, com pequenos ajustes)
        def _plot_and_save(fig_ax_or_plt, title_str, filename_suffix_str, plot_type_str, is_complex_layout=False):
            # fig_ax_or_plt pode ser plt ou um Axes (para subplots)
            # Se for um Axes, o figure já existe. Se for plt, ele opera na figura atual.
            # Assume plt se não for Axes de subplot
            current_plt = fig_ax_or_plt if hasattr(
                fig_ax_or_plt, 'savefig') else plt

            if not is_complex_layout:  # Não aplica tight_layout se já foi feito por subplots
                plt.tight_layout()

            safe_filename_suffix = "".join(
                c if c.isalnum() else "_" for c in filename_suffix_str)
            full_path = output_path_obj / f"{safe_filename_suffix}.png"

            try:
                current_plt.savefig(full_path, dpi=100)
                tool_logger.info(
                    f"Gráfico '{title_str}' salvo em: {full_path}")
                plot_detail = {
                    "tipo_plot": plot_type_str,
                    "descricao": title_str,
                    "caminho_arquivo": str(full_path)
                }
                plots_gerados_info_list.append(plot_detail)
            except Exception as e_save:
                tool_logger.error(
                    f"Erro ao salvar gráfico '{title_str}' em '{full_path}': {e_save}", exc_info=True)
                plots_gerados_info_list.append(
                    {"tipo_plot": plot_type_str, "descricao": title_str, "caminho_arquivo": None, "erro_salvamento": str(e_save)})
            finally:
                if current_plt == plt:  # Só fecha se for o plt global, não um Axes específico.
                    plt.close()  # Garante que a figura seja fechada

        # 1. Evolução de preços normalizada
        if "evolucao" in plots_a_gerar:
            fig, ax = plt.subplots(figsize=(12, 7))  # Cria figura e eixo
            for commodity in df_precos['commodity'].unique():
                df_comm = df_precos[df_precos['commodity']
                                    == commodity].sort_values(by='data').copy()
                if not df_comm.empty:
                    df_comm.loc[:, 'preco_normalizado'] = (
                        df_comm['preco_nacional'] / df_comm['preco_nacional'].iloc[0]) * 100
                    ax.plot(
                        df_comm['data'], df_comm['preco_normalizado'], label=f'{commodity} (Base 100)')
            ax.set_title(
                'Evolução dos Preços Nacionais - Base 100', fontsize=15)
            ax.set_xlabel('Data', fontsize=12)
            ax.set_ylabel('Índice Base 100', fontsize=12)
            ax.legend()
            ax.grid(True, linestyle='--', alpha=0.7)
            _plot_and_save(fig, 'Evolução dos Preços Nacionais - Base 100',
                           'evolucao_precos_normalizados', "evolucao_normalizada")
            plt.close(fig)  # Fecha a figura explicitamente

        # 2. Sazonalidade (requer resultados_analise_mercado)
        if "sazonalidade" in plots_a_gerar:
            if resultados_analise_mercado and isinstance(resultados_analise_mercado.get('commodities'), dict):
                fig, ax = plt.subplots(figsize=(12, 7))
                has_data_for_sazonal_plot = False
                for commodity, dados_commodity in resultados_analise_mercado['commodities'].items():
                    saz_data = dados_commodity.get(
                        'analise_sazonalidade_media_mensal')
                    # Assumindo que sua analysis_tool retorna uma lista de dicts {'mes': x, 'preco_medio_nacional': y}
                    # ou que você possa adaptar para pegar os dados da sazonalidade média.
                    # No seu market_analysis_tool, era algo como:
                    # "analise_sazonalidade_media_mensal": {"mes_pico_preco_medio": int(mes_pico_info['mes']), ...}
                    # Precisa de uma lista de (mês, preço_médio) para plotar.
                    # Vamos assumir que 'precos_medios_mensais' é uma lista de dicts [{'mes': X, 'preco_medio_nacional': Y}]
                    # que você pode ter gerado ou pode gerar a partir da sua analise_sazonalidade.

                    # Exemplo de como seria se 'analise_sazonalidade_media_mensal' fosse a tabela de precos_mensais
                    # da sua market_analysis_tool (que é o que faz mais sentido para este plot)
                    # Simplificação, idealmente seria uma lista de médias mensais
                    if saz_data and isinstance(saz_data, dict) and 'mes_pico_preco_medio' in saz_data:
                        # Esta parte precisaria de uma reestruturação da 'analise_sazonalidade_media_mensal' para ter todos os meses.
                        # Por ora, vou pular a plotagem se os dados não estiverem no formato de série temporal mensal.
                        # A sua market_analysis_tool_v2 já retorna 'precos_medios_mensais_list' que é ideal.
                        # Se estiver usando essa v2, substitua abaixo.
                        tool_logger.warning(
                            f"Plot de sazonalidade para {commodity} requer dados de médias mensais em formato de lista. Pulando por enquanto.")
                    # Formato ideal
                    elif saz_data and isinstance(saz_data, list) and all('mes' in d and 'preco_medio_nacional' in d for d in saz_data):
                        df_saz = pd.DataFrame(saz_data)
                        df_saz = df_saz.sort_values(by='mes')
                        ax.plot(
                            df_saz['mes'], df_saz['preco_medio_nacional'], marker='o', label=commodity)
                        has_data_for_sazonal_plot = True

                if has_data_for_sazonal_plot:
                    ax.set_title(
                        'Sazonalidade Média dos Preços por Mês', fontsize=15)
                    ax.set_xlabel('Mês', fontsize=12)
                    ax.set_ylabel('Preço Médio Nacional', fontsize=12)
                    ax.set_xticks(ticks=range(1, 13))
                    ax.set_xticklabels(
                        ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez'])
                    ax.legend()
                    ax.grid(True, linestyle='--', alpha=0.7)
                    _plot_and_save(fig, 'Sazonalidade Média dos Preços por Mês',
                                   'sazonalidade_precos_medios', "sazonalidade")
                else:
                    tool_logger.info(
                        "Nenhum dado de sazonalidade adequado encontrado em resultados_analise_mercado para plotar.")
                plt.close(fig)
            else:
                tool_logger.warning(
                    "Plot de 'sazonalidade' solicitado, mas 'resultados_analise_mercado[commodities][...][analise_sazonalidade_media_mensal]' não encontrado ou em formato inválido.")

        # 3. Correlação Açúcar x Etanol (Preço Nacional)
        if "correlacao" in plots_a_gerar:
            df_acucar = df_precos[df_precos['commodity'] == 'Açúcar'][[
                'data', 'preco_nacional']].rename(columns={'preco_nacional': 'preco_acucar'})
            df_etanol = df_precos[df_precos['commodity'] == 'Etanol'][[
                'data', 'preco_nacional']].rename(columns={'preco_nacional': 'preco_etanol'})

            if not df_acucar.empty and not df_etanol.empty:
                # Inner join para datas comuns
                df_corr = pd.merge(df_acucar, df_etanol,
                                   on='data', how='inner')
                if len(df_corr) >= 2:  # Precisa de pelo menos 2 pontos para linregress
                    fig, ax = plt.subplots(figsize=(10, 7))
                    sns.scatterplot(data=df_corr, x='preco_acucar',
                                    y='preco_etanol', alpha=0.7, ax=ax)

                    # Adiciona linha de tendência
                    slope, intercept, r_value, p_value, std_err = linregress(
                        df_corr['preco_acucar'], df_corr['preco_etanol'])
                    ax.plot(df_corr['preco_acucar'], intercept + slope * df_corr['preco_acucar'],
                            color='red', linestyle='--', label=f'Tendência (R²={r_value**2:.2f})')

                    ax.set_title(
                        'Correlação entre Preços Nacionais de Açúcar e Etanol', fontsize=15)
                    ax.set_xlabel('Preço Açúcar (R$/saca_50kg)',
                                  fontsize=12)  # Adicionar unidade
                    ax.set_ylabel('Preço Etanol (R$/litro)',
                                  fontsize=12)  # Adicionar unidade
                    ax.legend()
                    ax.grid(True, linestyle='--', alpha=0.7)
                    _plot_and_save(fig, 'Correlação Preços Açúcar vs Etanol',
                                   'correlacao_acucar_etanol', "correlacao")
                    plt.close(fig)
                else:
                    tool_logger.warning(
                        "Dados insuficientes após merge para plot de correlação Açúcar x Etanol.")
            else:
                tool_logger.warning(
                    "Dados de Açúcar ou Etanol ausentes para plot de correlação.")

        # 4. Projeções de preços (requer resultados_analise_mercado)
        if "projecao" in plots_a_gerar:
            if resultados_analise_mercado and isinstance(resultados_analise_mercado.get('commodities'), dict) and \
               any(comm_data.get('projecao_precos_linear_simples') for comm_data in resultados_analise_mercado['commodities'].values()):

                num_commodities_com_projecao = sum(1 for cd in resultados_analise_mercado['commodities'].values(
                ) if cd.get('projecao_precos_linear_simples', {}).get('datas_projetadas'))

                if num_commodities_com_projecao > 0:
                    fig, axes = plt.subplots(nrows=1, ncols=num_commodities_com_projecao, figsize=(
                        7 * num_commodities_com_projecao, 6), squeeze=False)
                    ax_idx = 0
                    for commodity, dados_commodity in resultados_analise_mercado['commodities'].items():
                        proj_data = dados_commodity.get(
                            'projecao_precos_linear_simples')
                        if proj_data and isinstance(proj_data.get('datas_projetadas'), list) and proj_data['datas_projetadas']:
                            ax = axes[0, ax_idx]
                            datas_projetadas = pd.to_datetime(
                                proj_data['datas_projetadas'])
                            precos_projetados = proj_data['precos_projetados']

                            # Pega o histórico para esta commodity
                            df_hist_comm = df_precos[df_precos['commodity'] == commodity].sort_values(
                                by='data')

                            ax.plot(
                                df_hist_comm['data'], df_hist_comm['preco_nacional'], label="Histórico", color='blue')
                            ax.plot(datas_projetadas, precos_projetados,
                                    linestyle='--', color='red', label="Projeção Linear")

                            # Se houver cenários na sua análise de mercado (você os tinha no código original)
                            # if 'cenario_pessimista' in proj_data and 'cenario_otimista' in proj_data:
                            #     ax.fill_between(datas_projetadas, proj_data['cenario_pessimista'], proj_data['cenario_otimista'],
                            #                     color='red', alpha=0.1, label="Intervalo Proj.")

                            ax.set_title(
                                f'Projeção de Preços - {commodity}', fontsize=14)
                            ax.set_xlabel('Data', fontsize=10)
                            ax.set_ylabel('Preço Nacional', fontsize=10)
                            ax.legend()
                            ax.grid(True, linestyle='--', alpha=0.6)
                            ax.tick_params(axis='x', rotation=30)
                            ax_idx += 1

                    if ax_idx > 0:  # Se algum subplot foi desenhado
                        _plot_and_save(fig, 'Projeções de Preços das Commodities',
                                       'projecoes_precos_mercado', "projecao", is_complex_layout=True)
                    plt.close(fig)
                else:
                    tool_logger.info(
                        "Nenhuma projeção de preço válida encontrada em 'resultados_analise_mercado' para plotar.")
            else:
                tool_logger.warning(
                    "Plot de 'projecao' solicitado, mas 'resultados_analise_mercado[commodities][...][projecao_precos_linear_simples]' não encontrado ou inválido.")

        # 5. Volatilidade (Desvio Padrão Móvel Anualizado)
        if "volatilidade" in plots_a_gerar:
            fig, ax = plt.subplots(figsize=(12, 7))
            has_vol_data = False
            for commodity in df_precos['commodity'].unique():
                df_comm = df_precos[df_precos['commodity']
                                    == commodity].sort_values(by='data').copy()
                if len(df_comm) > 30:  # Precisa de dados suficientes para janela de 30 dias
                    # pct_change() pode gerar NaN na primeira linha, dropna() remove isso
                    df_comm.loc[:, 'retorno_diario'] = df_comm['preco_nacional'].pct_change(
                    )
                    df_comm.loc[:, 'volatilidade_anualizada'] = df_comm['retorno_diario'].rolling(
                        window=30).std() * np.sqrt(252)  # 252 dias úteis
                    ax.plot(df_comm['data'], df_comm['volatilidade_anualizada'],
                            label=f'Volatilidade {commodity}')
                    has_vol_data = True

            if has_vol_data:
                ax.set_title(
                    'Volatilidade Anualizada dos Preços (Janela Móvel de 30 dias)', fontsize=15)
                ax.set_xlabel('Data', fontsize=12)
                ax.set_ylabel(
                    'Volatilidade Anualizada (Desvio Padrão)', fontsize=12)
                ax.legend()
                ax.grid(True, linestyle='--', alpha=0.7)
                # Formata eixo Y como porcentagem
                ax.yaxis.set_major_formatter(
                    FuncFormatter(lambda y, _: '{:.2%}'.format(y)))
                _plot_and_save(fig, 'Volatilidade Anualizada dos Preços',
                               'volatilidade_precos_mercado', "volatilidade")
            else:
                tool_logger.warning(
                    "Dados insuficientes para calcular e plotar volatilidade para qualquer commodity.")
            plt.close(fig)

        tool_logger.info(
            f"Geração de visualizações de mercado concluída. {len(plots_gerados_info_list)} plots foram processados.")
        return {
            "status": "sucesso",
            "message": f"Geração de visualizações concluída. {len(plots_gerados_info_list)} tipos de plots foram processados. Verifique os logs e a lista 'plots_gerados_info' para detalhes de salvamento.",
            # Lista de dicts com info de cada plot
            "plots_gerados_info": plots_gerados_info_list
        }

    except Exception as e:
        tool_logger.error(
            f"Erro inesperado ao gerar visualizações de mercado: {e}", exc_info=True)
        return {"status": "erro_inesperado_plots", "message": f"Erro Crítico ao gerar visualizações: {str(e)}", "plots_gerados_info": []}
