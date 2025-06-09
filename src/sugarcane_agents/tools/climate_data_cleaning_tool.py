# src/sugarcane_agents/tools/climate_data_cleaning_tool.py
from crewai.tools import tool
import pandas as pd
from typing import Optional, List, Dict, Any
from pathlib import Path
import logging

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("Climate Data Cleaning Tool")
def climate_data_cleaning_tool(
    input_csv_path: str,
    output_csv_path: Optional[str] = None,
    date_column: str = 'DATA',
    key_columns_for_dropna: Optional[List[str]] = None,
    rename_cols_to_snake: bool = False
) -> Dict[str, Any]:
    """
    Limpa um arquivo CSV de dados climáticos diários. Realiza conversão de datas,
    remoção de valores nulos em colunas chave, eliminação de duplicatas e, opcionalmente,
    renomeia colunas. Retorna um dicionário com o status e o caminho do arquivo limpo.
    """
    try:
        # Validação inicial do arquivo de entrada
        input_file = Path(input_csv_path)
        if not input_file.is_file():
            msg = f"Erro Crítico: Arquivo de entrada não encontrado em '{input_csv_path}'."
            # if tool_logger: tool_logger.error(msg)
            return msg

        df = pd.read_csv(input_csv_path, sep=";",
                         encoding="latin1", low_memory=False)
        # if tool_logger: tool_logger.info(f"Arquivo '{input_csv_path}' carregado. Shape original: {df.shape}")
    except pd.errors.EmptyDataError:
        msg = f"Erro Crítico: O arquivo CSV '{input_csv_path}' está vazio."
        # if tool_logger: tool_logger.error(msg)
        return msg
    except Exception as e:
        msg = f"Erro Crítico ao carregar o CSV '{input_csv_path}': {e}"
        # if tool_logger: tool_logger.error(msg, exc_info=True)
        return msg

    original_shape = df.shape
    original_cols = df.columns.tolist()  # Para referência

    # --- Renomeação de Colunas (Opcional) ---
    # Mantém o nome original para referência antes da renomeação
    current_date_column = date_column
    current_key_columns_for_dropna = key_columns_for_dropna if key_columns_for_dropna is not None else [
        'DATA', 'CHUVA', 'TEMP_MEDIA']

    if rename_cols_to_snake:
        # if tool_logger: tool_logger.info("Renomeando colunas para snake_case...")
        df.columns = [
            "_".join(col.strip().lower().replace(' ', '_').replace(
                '-', '_').replace('.', '_').split('_'))
            for col in df.columns
        ]
        # Atualiza os nomes das colunas de referência se a renomeação foi feita
        current_date_column = date_column.lower(
        ) if date_column.upper() in original_cols else date_column

        # Renomeia as colunas chave na lista se elas foram renomeadas no df
        temp_key_cols = []
        for key_col_orig in current_key_columns_for_dropna:
            # Tenta encontrar o equivalente snake_case da coluna original
            found_snake_case = False
            for orig_col_idx, df_col_name_orig in enumerate(original_cols):
                if df_col_name_orig == key_col_orig:  # Encontrou a coluna original
                    # Pega o nome snake_case correspondente
                    temp_key_cols.append(df.columns[orig_col_idx])
                    found_snake_case = True
                    break
            # Se a coluna chave original não estava no df, mantém o nome (pode dar erro depois)
            if not found_snake_case:
                temp_key_cols.append(key_col_orig)
        current_key_columns_for_dropna = temp_key_cols
        # if tool_logger: tool_logger.info(f"Colunas após renomeação (se aplicável): {df.columns.tolist()}")
        # if tool_logger: tool_logger.info(f"Coluna de data para processamento: {current_date_column}")
        # if tool_logger: tool_logger.info(f"Colunas chave para dropna para processamento: {current_key_columns_for_dropna}")

    # --- Conversão da Coluna de Data ---
    if current_date_column not in df.columns:
        msg = f"Erro Crítico: Coluna de data '{current_date_column}' (esperada após possível renomeação de '{date_column}') não encontrada no CSV. Colunas disponíveis: {df.columns.tolist()}"
        # if tool_logger: tool_logger.error(msg)
        return msg

    try:
        df[current_date_column] = pd.to_datetime(
            df[current_date_column], dayfirst=True, errors='coerce')
        # Se todas as datas viraram NaT e havia dados
        if df[current_date_column].isnull().all() and original_shape[0] > 0:
            msg = f"Erro Crítico: Todas as datas na coluna '{current_date_column}' resultaram em NaT (Not a Time) após a conversão. Verifique o formato das datas no arquivo (esperado DD/MM/YYYY ou similar que dayfirst=True consiga parsear) ou o nome da coluna."
            # if tool_logger: tool_logger.error(msg)
            return msg
        # if tool_logger: tool_logger.info(f"Coluna '{current_date_column}' convertida para datetime.")
    except Exception as e:
        msg = f"Erro Crítico ao converter a coluna de data '{current_date_column}': {e}"
        # if tool_logger: tool_logger.error(msg, exc_info=True)
        return msg

    # --- Remoção de NaNs nas Colunas Chave ---
    cols_existentes_para_dropna = [
        col for col in current_key_columns_for_dropna if col in df.columns]

    # Se especificou colunas chave mas nenhuma existe
    if not cols_existentes_para_dropna and current_key_columns_for_dropna:
        msg = f"Aviso: Nenhuma das colunas chave especificadas para dropna ({current_key_columns_for_dropna}) foi encontrada no dataset. Nenhuma linha removida por este critério."
        # if tool_logger: tool_logger.warning(msg)
    elif cols_existentes_para_dropna:
        # if tool_logger: tool_logger.info(f"Removendo NaNs com base nas colunas chave existentes: {cols_existentes_para_dropna}")
        df = df.dropna(subset=cols_existentes_para_dropna)
        # if tool_logger: tool_logger.info(f"Shape após dropna: {df.shape}")
    # Se current_key_columns_for_dropna estava vazio/None e cols_existentes_para_dropna também, não faz nada.

    # --- Remoção de Duplicatas ---
    # if tool_logger: tool_logger.info("Removendo linhas duplicadas...")
    df = df.drop_duplicates(keep='first').reset_index(drop=True)
    # if tool_logger: tool_logger.info(f"Shape após drop_duplicates: {df.shape}")

    # --- Preparar Caminho de Saída ---
    if output_csv_path:
        final_output_path = Path(output_csv_path)
        # Garante que o diretório pai exista se um caminho completo for fornecido
        final_output_path.parent.mkdir(parents=True, exist_ok=True)
    else:
        # Cria nome de arquivo default na pasta data/processed
        output_folder = Path("data/processed")
        output_folder.mkdir(parents=True, exist_ok=True)
        # Usa stem do arquivo de entrada original para o nome
        input_stem = Path(input_csv_path).stem
        final_output_path = output_folder / f"{input_stem}_cleaned.csv"

    # --- Salvar o DataFrame Limpo ---
    try:
        df.to_csv(final_output_path, sep=";", encoding="latin1", index=False)
        # if tool_logger: tool_logger.info(f"CSV limpo salvo com sucesso em: {final_output_path}")
    except Exception as e:
        msg = f"Erro Crítico ao salvar o CSV limpo em '{final_output_path}': {e}"
        # if tool_logger: tool_logger.error(msg, exc_info=True)
        return msg

    return (
        f"Sucesso: Limpeza de dados climáticos concluída. "
        f"Shape original: {original_shape}, Shape final: {df.shape}. "
        f"Arquivo salvo em: {str(final_output_path)}"
    )
