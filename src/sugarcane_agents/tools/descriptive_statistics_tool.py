# src/sugarcane_agents/tools/descriptive_statistics_tool.py
from crewai.tools import tool
import pandas as pd
import os
import logging
from typing import Optional, Dict, Any

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)

@tool("Descriptive Statistics Generator Tool")
def descriptive_statistics_tool(
    file_path: str,
    output_csv_path: Optional[str] = "data/relatorios/exploracao_dados/estatisticas_descritivas.csv"
) -> Dict[str, Any]:
    """
    Gera um conjunto abrangente de estatísticas descritivas para as colunas numéricas
    de um arquivo CSV e salva esses resultados em um novo arquivo CSV.
    Inclui contagens, média, desvio padrão, mínimo, máximo, percentis (25%, 50%, 75%),
    variância, assimetria (skewness), curtose (kurtosis) e contagem de valores NaN.

    Args:
        file_path (str): Caminho do arquivo CSV de entrada a ser analisado.
                         Espera-se que use ';' como separador. O encoding não é especificado aqui,
                         assumindo que o pandas o inferirá ou usará um default.
        output_csv_path (Optional[str]): Caminho completo onde o arquivo CSV com as estatísticas
                                         descritivas será salvo. Se não fornecido, um caminho
                                         padrão em 'data/relatorios/exploracao_dados/' será usado.

    Returns:
        Union[str, Dict[str, Any]]: Um dicionário com status de sucesso e o caminho do arquivo gerado,
                                     ou uma string de mensagem de erro detalhada.
                                     (Idealmente, todos os retornos seriam dicionários).
    """
    tool_logger.info(
        f"Gerando estatísticas descritivas para o arquivo: {file_path}"
    )
    try:
        # Boa prática verificar existência primeiro
        if not os.path.exists(file_path):
            error_msg = f"Erro Crítico: Arquivo de dados não encontrado em '{file_path}'."
            tool_logger.error(error_msg)
            return {"status": "erro_arquivo_nao_encontrado", "message": error_msg}

        # Considerar adicionar encoding='latin1' se for o padrão dos seus CSVs
        df = pd.read_csv(file_path, sep=';', low_memory=False)
        tool_logger.info(f"Arquivo '{file_path}' carregado. Shape: {df.shape}")

        df_numeric = df.select_dtypes(include=['number'])
        if df_numeric.empty:
            warn_msg = (
                f"Nenhuma coluna numérica encontrada em '{file_path}' para gerar estatísticas."
            )
            tool_logger.warning(warn_msg)
            # Retornar um dicionário para consistência
            return {"status": "aviso_sem_colunas_numericas", "message": warn_msg}

        tool_logger.info(
            f"Calculando estatísticas descritivas para {len(df_numeric.columns)} colunas numéricas.")
        stats = df_numeric.describe(
            percentiles=[.25, .5, .75]).transpose()

        # Adiciona variância, skewness e kurtosis
        try:
            # ddof=1 para variância amostral, padrão do pandas
            stats['variance'] = df_numeric.var(ddof=1)
            stats['skewness'] = df_numeric.skew()
            # Curtose de Fisher (normal = 0)
            stats['kurtosis'] = df_numeric.kurtosis()
            tool_logger.info(
                "Estatísticas adicionais (variância, skewness, kurtosis) calculadas.")
        except Exception as e:
            tool_logger.warning(
                f"Aviso: Não foi possível calcular todas as estatísticas adicionais (var, skew, kurtosis): {e}"
            )

        # Adiciona contagem de NaNs para TODAS as colunas originais (numéricas e não numéricas)
        nan_counts = df.isnull().sum().rename('NaN_Count')
        # 'left' para manter todas as colunas numéricas de stats
        stats = stats.join(nan_counts, how='left')
        # e adicionar NaN_Count onde houver correspondência.
        # Se uma coluna numérica não tiver NaNs, o valor será 0. Se uma coluna em nan_counts não estiver em stats (não numérica), será ignorada no join.
        # Para colunas numéricas que não tinham NaNs, o NaN_Count virá como NaN do join, então preenchemos com 0.
        stats['NaN_Count'] = stats['NaN_Count'].fillna(0).astype(int)

        # Garante que o diretório de output exista
        output_dir = os.path.dirname(output_csv_path)
        # Verifica se output_dir não é string vazia
        if output_dir and not os.path.exists(output_dir):
            tool_logger.info(f"Criando diretório de saída: {output_dir}")
            os.makedirs(output_dir, exist_ok=True)

        # Salva com separador decimal '.' para maior compatibilidade
        stats.to_csv(output_csv_path, sep=';', decimal='.',
                     encoding='utf-8')  # Sugestão: utf-8
        tool_logger.info(
            f"Estatísticas descritivas salvas em '{output_csv_path}'.")

        success_msg = (
            f"Estatísticas descritivas calculadas com sucesso para '{os.path.basename(file_path)}' "
            f"e salvas em '{output_csv_path}'."
        )
        return {"status": "sucesso", "message": success_msg, "output_file_path": output_csv_path}

    except pd.errors.EmptyDataError:
        error_msg = f"Erro Crítico: O arquivo CSV '{file_path}' está vazio."
        tool_logger.error(error_msg)
        return {"status": "erro_arquivo_vazio", "message": error_msg}
    except Exception as e:
        error_msg = (
            f"Erro inesperado ao gerar estatísticas descritivas para '{file_path}': {e}"
        )
        tool_logger.error(error_msg, exc_info=True)
        return {"status": "erro_inesperado", "message": error_msg}
