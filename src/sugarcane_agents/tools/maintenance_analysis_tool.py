from crewai.tools import tool  # CORRETO!
import pandas as pd
import logging
# Adicionado List para colunas_essenciais
from typing import Dict, Any, Union, List
# Adicionado para os.path.dirname (embora não usado na versão final do path)
import os
from pathlib import Path  # Boa prática para manipulação de caminhos

# Configuração do logger
tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("Maintenance Data Analysis Tool")  # Nome para o agente
def maintenance_analysis_tool(  # Nome da função Python
    # O input 'df_manutencao' deve ser uma LISTA DE DICIONÁRIOS para ser consistente
    # com a forma como os LLMs geralmente produzem dados tabulares ou como outras ferramentas podem passar dados.
    # A conversão para DataFrame é feita internamente.
    data_manutencao: Union[List[Dict[str, Any]], Dict[str, Any]],
    top_n_problematic_machines: int = 5  # Parâmetro para controlar o 'top N'
) -> Dict[str, Any]:  # Padronizando o retorno para um dicionário, incluindo status
    """
    Realiza uma análise estatística descritiva e agrupada sobre dados de manutenção de máquinas agrícolas.
    A ferramenta espera dados tabulares (idealmente como lista de dicionários) contendo informações
    sobre eventos de manutenção, incluindo IDs de máquina, custos, tempo de inatividade, tipo de manutenção,
    tipo de máquina, componente afetado e data da manutenção.

    Principais Análises Realizadas:
    - Estatísticas gerais sobre o conjunto de dados de manutenção.
    - Análise agregada por tipo de manutenção (quantidade, custo total/médio, tempo de inatividade total/médio).
    - Análise agregada por tipo de máquina.
    - Análise agregada por componente afetado (ordenado por frequência).
    - Análise temporal (mensal) da quantidade de eventos, custo e tempo de inatividade.
    - Identificação das Top N máquinas mais problemáticas por custo total e por frequência de manutenção.

    Args:
        data_manutencao (Union[List[Dict[str, Any]], Dict[str, Any]]):
            Os dados de manutenção, fornecidos como uma lista de dicionários (onde cada dicionário é um registro/linha)
            ou um dicionário que o pandas.DataFrame() possa interpretar.
            Colunas essenciais esperadas: 'id_maquina', 'custo_manutencao_brl', 'tempo_inatividade_horas',
            'tipo_manutencao', 'tipo_maquina', 'componente_afetado', 'data_manutencao'.
        top_n_problematic_machines (int): Número de máquinas a serem listadas nos rankings de "mais problemáticas".
                                          Default: 5.

    Returns:
        Dict[str, Any]: Um dicionário contendo o status da operação ("sucesso" ou "erro"),
                        uma mensagem descritiva e, em caso de sucesso, um dicionário aninhado
                        com todas as análises realizadas.
    """
    tool_logger.info(
        f"Iniciando análise de dados de manutenção. Top N máquinas: {top_n_problematic_machines}")

    if not isinstance(data_manutencao, (list, dict)) or not data_manutencao:
        msg = "Input 'data_manutencao' deve ser uma lista de dicionários ou um dicionário, e não pode ser vazio."
        tool_logger.error(msg)
        return {"status": "erro_input_invalido", "message": f"Erro Crítico: {msg}"}

    try:
        df_manutencao = pd.DataFrame(data_manutencao)
        if df_manutencao.empty:
            msg = "DataFrame de manutenção está vazio após conversão dos dados de entrada. Verifique 'data_manutencao'."
            tool_logger.warning(msg)
            return {"status": "aviso_dataframe_vazio", "message": msg, "analises": {}}

    except ValueError as ve:
        msg = f"Erro ao converter 'data_manutencao' para DataFrame: {ve}. Verifique o formato dos dados."
        tool_logger.error(msg, exc_info=True)
        return {"status": "erro_conversao_dataframe", "message": f"Erro Crítico: {msg}"}
    except Exception as e_df:
        msg = f"Erro inesperado ao criar DataFrame a partir de 'data_manutencao': {e_df}."
        tool_logger.error(msg, exc_info=True)
        return {"status": "erro_inesperado_dataframe", "message": f"Erro Crítico: {msg}"}

    tool_logger.info(
        f"DataFrame de manutenção carregado. Shape: {df_manutencao.shape}")
    resultados: Dict[str, Any] = {}

    # Validação de colunas essenciais
    colunas_essenciais = [
        'id_maquina', 'custo_manutencao_brl', 'tempo_inatividade_horas',
        'tipo_manutencao', 'tipo_maquina', 'componente_afetado', 'data_manutencao'
    ]
    colunas_faltantes = [
        col for col in colunas_essenciais if col not in df_manutencao.columns]
    if colunas_faltantes:
        msg = f"Colunas essenciais não encontradas no DataFrame: {', '.join(colunas_faltantes)}."
        tool_logger.error(msg)
        return {"status": "erro_colunas_faltantes", "message": f"Erro Crítico: {msg}"}

    try:
        # --- Pré-processamento Interno ---
        # Conversão de datas e tipos numéricos (importante fazer antes das agregações)
        df_manutencao['data_manutencao'] = pd.to_datetime(
            df_manutencao['data_manutencao'], errors='coerce')

        colunas_para_numerico = [
            'custo_manutencao_brl', 'tempo_inatividade_horas']
        for col_num in colunas_para_numerico:
            # Tenta converter apenas se for string
            if df_manutencao[col_num].dtype == 'object':
                df_manutencao[col_num] = df_manutencao[col_num].astype(
                    str).str.replace(',', '.', regex=False)
            df_manutencao[col_num] = pd.to_numeric(
                df_manutencao[col_num], errors='coerce')
            # Considerar imputação ou alerta se houver NaNs após conversão em colunas de custo/tempo
            if df_manutencao[col_num].isnull().any():
                tool_logger.warning(
                    f"Coluna '{col_num}' contém NaNs após tentativa de conversão para numérico. Isso pode afetar as somas e médias.")

        # 🔹 Estatísticas Gerais
        # Tratar NaT para min/max de data
        data_min = df_manutencao['data_manutencao'].min()
        data_max = df_manutencao['data_manutencao'].max()

        resultados['estatisticas_gerais'] = {
            'total_registros_manutencao': int(len(df_manutencao)),
            'total_maquinas_distintas': int(df_manutencao['id_maquina'].nunique()),
            'custo_total_manutencao_brl': float(df_manutencao['custo_manutencao_brl'].sum()),
            'tempo_total_inatividade_horas': float(df_manutencao['tempo_inatividade_horas'].sum()),
            'custo_medio_por_manutencao_brl': float(df_manutencao['custo_manutencao_brl'].mean()),
            'tempo_medio_inatividade_por_manutencao_horas': float(df_manutencao['tempo_inatividade_horas'].mean()),
            'data_manutencao_mais_antiga': data_min.strftime('%Y-%m-%d') if pd.notna(data_min) else "N/A",
            'data_manutencao_mais_recente': data_max.strftime('%Y-%m-%d') if pd.notna(data_max) else "N/A",
        }
        tool_logger.info("Estatísticas gerais calculadas.")

        # Funções de agregação com tratamento para garantir float (e não Series/numpy types)
        agg_funcs = {
            'quantidade_eventos': ('id_maquina', 'count'),
            'custo_total_brl': ('custo_manutencao_brl', lambda x: float(x.sum())),
            'custo_medio_brl': ('custo_manutencao_brl', lambda x: float(x.mean())),
            'tempo_total_inatividade_horas': ('tempo_inatividade_horas', lambda x: float(x.sum())),
            'tempo_medio_inatividade_horas': ('tempo_inatividade_horas', lambda x: float(x.mean()))
        }

        # 🔹 Análise por Tipo de Manutenção
        analise_tipo = df_manutencao.groupby(
            'tipo_manutencao', observed=False).agg(**agg_funcs).reset_index()
        resultados['analise_por_tipo_manutencao'] = analise_tipo.to_dict(
            orient='records')
        tool_logger.info("Análise por tipo de manutenção concluída.")

        # 🔹 Análise por Tipo de Máquina
        analise_maquina = df_manutencao.groupby(
            'tipo_maquina', observed=False).agg(**agg_funcs).reset_index()
        resultados['analise_por_tipo_maquina'] = analise_maquina.to_dict(
            orient='records')
        tool_logger.info("Análise por tipo de máquina concluída.")

        # 🔹 Análise por Componente Afetado
        analise_componente = df_manutencao.groupby('componente_afetado', observed=False).agg(
            **agg_funcs).reset_index().sort_values(by='quantidade_eventos', ascending=False)
        resultados['analise_por_componente_afetado'] = analise_componente.to_dict(
            orient='records')
        tool_logger.info("Análise por componente afetado concluída.")

        # 🔹 Análise Temporal (Mensal)
        # Usar .copy() para evitar SettingWithCopyWarning
        df_temporal = df_manutencao.dropna(subset=['data_manutencao']).copy()
        if not df_temporal.empty:
            # Usar .loc para atribuição segura e evitar SettingWithCopyWarning
            df_temporal.loc[:, 'mes_ano_manutencao'] = df_temporal['data_manutencao'].dt.to_period(
                'M').astype(str)

            analise_temporal = df_temporal.groupby('mes_ano_manutencao', observed=False).agg(
                quantidade_eventos=('id_maquina', 'count'),
                custo_total_brl=('custo_manutencao_brl',
                                 lambda x: float(x.sum())),
                tempo_total_inatividade_horas=(
                    'tempo_inatividade_horas', lambda x: float(x.sum()))
            ).reset_index().sort_values(by='mes_ano_manutencao')
            resultados['analise_temporal_mensal'] = analise_temporal.to_dict(
                orient='records')
            tool_logger.info("Análise temporal mensal concluída.")
        else:
            resultados['analise_temporal_mensal'] = []
            tool_logger.info(
                "Nenhum dado de data válido para análise temporal mensal.")

        # 🔹 Top N Máquinas Problemáticas
        # Usando as mesmas agg_funcs, mas agrupando por id_maquina
        maquinas_stats_agg_funcs = {
            'custo_total_brl': ('custo_manutencao_brl', lambda x: float(x.sum())),
            # ou qualquer outra coluna para contar
            'quantidade_eventos': ('id_maquina', 'count'),
            'tempo_total_inatividade_horas': ('tempo_inatividade_horas', lambda x: float(x.sum()))
        }
        maquinas_agrupado = df_manutencao.groupby('id_maquina', observed=False).agg(
            **maquinas_stats_agg_funcs).reset_index()

        maquinas_por_custo = maquinas_agrupado.sort_values(
            by='custo_total_brl', ascending=False)
        resultados['top_maquinas_por_custo'] = maquinas_por_custo.head(
            top_n_problematic_machines).to_dict(orient='records')

        maquinas_por_frequencia = maquinas_agrupado.sort_values(
            by='quantidade_eventos', ascending=False)
        resultados['top_maquinas_por_frequencia'] = maquinas_por_frequencia.head(
            top_n_problematic_machines).to_dict(orient='records')
        tool_logger.info(
            f"Análise das top {top_n_problematic_machines} máquinas problemáticas concluída.")

        tool_logger.info(
            "Análise de dados de manutenção totalmente concluída com sucesso.")
        return {"status": "sucesso", "message": "Análise de dados de manutenção concluída.", "analises": resultados}

    except Exception as e:
        tool_logger.error(
            f"Erro durante a análise de dados de manutenção: {e}", exc_info=True)
        # Retornar um dicionário de erro consistente
        return {"status": "erro_inesperado_analise", "message": f"Erro Crítico durante a análise: {str(e)}"}
