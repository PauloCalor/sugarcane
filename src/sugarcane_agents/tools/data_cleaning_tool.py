# src/sugarcane_agents/tools/data_cleaning_tool.py
from crewai.tools import tool
import pandas as pd
import logging
from typing import Optional, List, Dict, Any, Union

# Configuração do logger
tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


# Função auxiliar interna (prefixada com _ para indicar uso interno)
def _rename_columns_to_snake_case(df: pd.DataFrame) -> pd.DataFrame:
    """Renomeia colunas do DataFrame para snake_case."""
    new_columns = {}
    original_cols = df.columns.tolist()  # Para logar a mudança
    for col in original_cols:
        # Lógica de normalização mais robusta
        new_col_name = str(col).strip().lower()
        new_col_name = new_col_name.replace(
            ' ', '_').replace('-', '_').replace('.', '_')
        # Remove múltiplos underscores e os das extremidades
        new_col_name = "_".join(filter(None, new_col_name.split('_')))
        new_columns[col] = new_col_name

    df_renamed = df.rename(columns=new_columns)
    # Logar apenas se houver mudança para não poluir
    if list(original_cols) != list(df_renamed.columns):
        tool_logger.info(
            f"Colunas renomeadas para snake_case. Ex: de '{original_cols[0]}' para '{df_renamed.columns[0]}'.")
    return df_renamed


# Função auxiliar interna
def _handle_missing_values(
    df: pd.DataFrame,
    categorical_fill_value: str = 'DESCONHECIDO',
    numeric_fill_strategy: str = 'median'  # 'median' ou 'mean'
) -> pd.DataFrame:
    """Trata valores nulos em colunas objeto/categóricas e numéricas."""
    tool_logger.info(
        f"Iniciando tratamento de valores ausentes. Estratégia numérica: {numeric_fill_strategy}, Preenchimento categórico: '{categorical_fill_value}'.")
    for col in df.columns:
        if df[col].isnull().any():
            num_nulls = df[col].isnull().sum()
            if pd.api.types.is_object_dtype(df[col]) or pd.api.types.is_categorical_dtype(df[col]):
                df[col] = df[col].fillna(categorical_fill_value)
                tool_logger.info(
                    f"Coluna categórica/objeto '{col}': {num_nulls} NaNs preenchidos com '{categorical_fill_value}'.")
            elif pd.api.types.is_numeric_dtype(df[col]):
                fill_value = None
                if numeric_fill_strategy == 'median':
                    fill_value = df[col].median()
                elif numeric_fill_strategy == 'mean':
                    fill_value = df[col].mean()
                else:
                    tool_logger.warning(
                        f"Estratégia de preenchimento numérico '{numeric_fill_strategy}' não reconhecida para a coluna '{col}'. Nenhum preenchimento aplicado.")
                    continue  # Pula para a próxima coluna

                if pd.notna(fill_value):
                    df[col] = df[col].fillna(fill_value)
                    tool_logger.info(
                        f"Coluna numérica '{col}': {num_nulls} NaNs preenchidos com {numeric_fill_strategy} ({fill_value:.2f}).")
                else:
                    tool_logger.warning(
                        f"Coluna numérica '{col}': {num_nulls} NaNs encontrados, mas não foi possível calcular {numeric_fill_strategy} (ex: coluna inteira NaN). Nenhum preenchimento aplicado.")
            elif pd.api.types.is_datetime64_any_dtype(df[col]):
                # Para colunas de data, geralmente não se preenche com média/mediana.
                # Poderia ser 'NaT' ou uma data específica, ou deixar como está e tratar depois.
                tool_logger.warning(
                    f"Coluna datetime '{col}': {num_nulls} NaNs encontrados. Nenhuma estratégia de imputação padrão aplicada por esta ferramenta.")
            # Adicionar outros tipos se necessário (ex: booleanos)
    return df


@tool("General Data Cleaning Tool")
def data_cleaning_tool(
    data: Union[List[Dict[str, Any]], Dict[str, Any]],
    rename_cols_to_snake: bool = True,
    handle_nulls: bool = True,
    categorical_null_fill: str = 'DESCONHECIDO',
    numeric_null_strategy: str = 'median',
    remove_duplicates: bool = True
) -> Dict[str, Any]:
    """
    Realiza um conjunto de operações de limpeza essenciais em dados tabulares que estão
    em memória (lista de dicionários). Inclui remoção de duplicatas, renomeação de colunas
    e tratamento de valores nulos. Retorna os dados limpos ('cleaned_data') em um dicionário estruturado.
    """
    tool_logger.info(
        f"Iniciando limpeza de dados. Opções: rename_snake={rename_cols_to_snake}, handle_nulls={handle_nulls} (cat: '{categorical_null_fill}', num: '{numeric_null_strategy}'), remove_duplicates={remove_duplicates}.")

    try:
        # Verifica se data não é None ou vazia
        if not isinstance(data, (list, dict)) or not data:
            msg = "Dados de entrada ('data') estão ausentes ou em formato inválido. Esperado lista de dicionários ou dicionário."
            tool_logger.error(msg)
            return {"status": "erro_dados_entrada", "message": f"Erro Crítico: {msg}"}

        df = pd.DataFrame(data)
        if df.empty and isinstance(data, list) and len(data) > 0 and all(isinstance(item, dict) and not item for item in data):
            tool_logger.warning(
                "DataFrame criado a partir de lista de dicionários vazios. Procedendo, mas o resultado será vazio.")
        elif df.empty and data:  # Dados não eram vazios, mas o DataFrame ficou.
            tool_logger.warning(
                "DataFrame está vazio após conversão dos dados de entrada. Verifique o formato de 'data'.")
            # Decide se isso é um erro ou um caso a ser processado. Por ora, continua e deve retornar dados vazios.

        original_shape = df.shape
        tool_logger.info(
            f"DataFrame criado a partir dos dados. Shape original: {original_shape}")

        if remove_duplicates:
            num_duplicates_before = df.duplicated().sum()
            if num_duplicates_before > 0:
                df = df.drop_duplicates(keep='first').reset_index(drop=True)
                tool_logger.info(
                    f"{num_duplicates_before} linhas duplicadas removidas. Novo shape: {df.shape}")
            else:
                tool_logger.info("Nenhuma linha duplicada encontrada.")

        if rename_cols_to_snake:
            df = _rename_columns_to_snake_case(df)  # Chama a função auxiliar

        if handle_nulls:
            df = _handle_missing_values(  # Chama a função auxiliar
                df, categorical_fill_value=categorical_null_fill,
                numeric_fill_strategy=numeric_null_strategy
            )

        cleaned_data_records = df.to_dict(orient='records')
        tool_logger.info(
            f"Limpeza concluída. Shape original: {original_shape}, shape após limpeza: {df.shape}")

        return {
            "status": "sucesso",
            "message": f"Limpeza de dados concluída. Shape original: {original_shape}, shape final: {df.shape}.",
            "cleaned_data": cleaned_data_records,
            "original_rows": original_shape[0],
            "cleaned_rows": df.shape[0],
            "columns_after_cleaning": df.columns.tolist()
        }

    except ValueError as ve:  # Erro comum se 'data' não for compatível com pd.DataFrame()
        error_msg = f"Erro de valor ao tentar converter 'data' para DataFrame ou durante a limpeza. Verifique o formato dos dados. Detalhe: {ve}"
        tool_logger.error(error_msg, exc_info=True)
        return {"status": "erro_conversao_ou_limpeza", "message": f"Erro Crítico: {error_msg}"}
    except Exception as e:
        error_msg = f"Erro inesperado durante a limpeza de dados: {e}"
        tool_logger.error(error_msg, exc_info=True)
        return {"status": "erro_inesperado_limpeza", "message": f"Erro Crítico: {error_msg}"}
