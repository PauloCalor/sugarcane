# src/sugarcane_agents/tools/csv_loader_tool.py
from crewai.tools import tool
import pandas as pd
import os
import logging
from typing import Optional, Union, List, Dict, Any

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("CSV Loader Tool")
def csv_loader_tool(
    file_path: str,
    separator: str = ';',
    encoding: str = 'latin1',
    dtype: Optional[Dict[str, Any]] = None,
    parse_dates: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Carrega um arquivo CSV em um DataFrame pandas. Suporta especificar separador,
    encoding, dtypes e parse de datas. Retorna um dicionário com status, metadados
    e uma amostra dos dados ('data_sample').
    """
    tool_logger.info(f"Tentando carregar CSV de: {file_path}")

    if not os.path.exists(file_path):
        msg = f"Arquivo CSV não encontrado em '{file_path}'."
        tool_logger.error(msg)
        return {"status": "erro_arquivo_nao_encontrado", "message": msg, "file_path": file_path}

    try:
        df = pd.read_csv(
            file_path,
            sep=separator,
            encoding=encoding,
            dtype=dtype,
            parse_dates=parse_dates,
            low_memory=False  # Boa prática para evitar inferência de tipo mista em arquivos grandes
        )
        tool_logger.info(
            f"CSV '{file_path}' carregado com sucesso. Shape: {df.shape}")

        return {
            "status": "sucesso",
            "message": f"CSV '{file_path}' carregado com sucesso.",
            "file_path": file_path,
            "shape": {"rows": df.shape[0], "columns": df.shape[1]},
            "columns": df.columns.tolist(),
            # Amostra útil para o agente
            "data_sample": df.head(5).to_dict(orient="records")
        }
    except pd.errors.EmptyDataError:
        msg = f"O arquivo CSV '{file_path}' está vazio."
        tool_logger.error(msg)
        return {"status": "erro_arquivo_vazio", "message": msg, "file_path": file_path}
    except ValueError as ve:  # Captura erros de parsing de data ou dtype mais especificamente
        msg = f"Erro de valor ao processar CSV '{file_path}' (possivelmente formato de data ou dtype inválido): {str(ve)}"
        tool_logger.error(msg, exc_info=True)
        return {"status": "erro_valor_csv", "message": msg, "file_path": file_path}
    except Exception as e:
        msg = f"Erro inesperado ao carregar CSV '{file_path}': {str(e)}"
        tool_logger.error(msg, exc_info=True)
        return {"status": "erro_inesperado_csv", "message": msg, "file_path": file_path}
