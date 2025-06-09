# src/sugarcane_agents/tools/data_summary_tool.py
from crewai.tools import tool
import pandas as pd
import logging
from typing import List, Dict, Any, Union

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("DataFrame General Summary Tool")
def data_summary_tool(
    data: List[Dict[str, Any]],
    num_top_columns_to_list: int = 10
) -> Dict[str, Any]:
    """
    Gera um resumo geral de um conjunto de dados em memória (lista de dicionários),
    incluindo número total de linhas, colunas e uma lista dos nomes das primeiras N colunas.
    Retorna um dicionário com o status e o resumo.
    """
    tool_logger.info(
        f"Gerando resumo geral para os dados fornecidos. Listando as primeiras {num_top_columns_to_list} colunas.")

    if not isinstance(data, list):
        msg = "Erro Crítico: Os dados de entrada ('data') não são uma lista. Esperado List[Dict[str, Any]]."
        tool_logger.error(msg)
        return {"status": "erro_tipo_entrada", "message": msg}

    if not data:  # Lista vazia
        msg = "Aviso: Os dados de entrada ('data') são uma lista vazia. Não é possível gerar resumo."
        tool_logger.warning(msg)
        return {"status": "aviso_dados_vazios",
                "message": msg,
                "total_records": 0,
                "total_columns": 0,
                "sample_column_names": []}

    try:
        df = pd.DataFrame(data)

        # Mesmo que a lista 'data' não seja vazia, o DataFrame pode se tornar vazio
        # se, por exemplo, for uma lista de dicionários vazios: [{}, {}]
        if df.empty:
            # Determina se as colunas podem ser inferidas do primeiro item (se houver)
            column_names_from_first_item = list(
                data[0].keys()) if isinstance(data[0], dict) else []
            num_cols = len(column_names_from_first_item)

            msg = "O DataFrame resultante está vazio (ex: lista de dicionários vazios ou dados não tabulares). As informações de coluna podem ser baseadas no primeiro item, se aplicável."
            tool_logger.warning(msg)
            return {
                "status": "aviso_dataframe_vazio",
                "message": msg,
                "total_records": 0,
                # Pode ser 0 se data[0] não for dict ou for vazio
                "total_columns": num_cols,
                "sample_column_names": column_names_from_first_item[:num_top_columns_to_list]
            }

        num_rows, num_cols = df.shape
        # Garante que não tentemos pegar mais colunas do que existem
        actual_num_to_list = min(num_top_columns_to_list, num_cols)
        sample_columns = df.columns.tolist()[:actual_num_to_list]

        summary_dict = {
            "total_records": int(num_rows),  # Garante tipo int
            "total_columns": int(num_cols),  # Garante tipo int
            "sample_column_names": sample_columns
            # A chave f"top_{num_top_columns_to_list}_column_names" foi alterada para uma chave fixa
            # para facilitar o parsing pelo LLM. O número de colunas listadas pode ser inferido
            # pelo tamanho da lista sample_column_names ou pelo parâmetro original.
        }

        tool_logger.info(f"Resumo do DataFrame gerado: {summary_dict}")
        return {"status": "sucesso", "message": "Resumo dos dados gerado com sucesso.", "summary": summary_dict}

    except ValueError as ve:  # Erro comum se 'data' não for compatível com pd.DataFrame()
        error_msg = f"Erro de valor ao tentar converter 'data' para DataFrame. Verifique o formato dos dados. Detalhe: {ve}"
        tool_logger.error(error_msg, exc_info=True)
        return {"status": "erro_conversao_dataframe", "message": f"Erro Crítico: {error_msg}"}
    except Exception as e:
        error_msg = f"Erro inesperado ao gerar resumo do DataFrame: {e}"
        tool_logger.error(error_msg, exc_info=True)
        return {"status": "erro_inesperado_resumo", "message": f"Erro Crítico: {error_msg}"}
