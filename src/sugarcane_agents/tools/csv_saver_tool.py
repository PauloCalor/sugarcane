# src/sugarcane_agents/tools/csv_saver_tool.py
from crewai.tools import tool
import pandas as pd
import os
import logging
from typing import Dict, Any, Union, List

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("CSV Data Saver Tool")
def csv_saver_tool(
    output_path: str,
    data: Union[List[Dict[str, Any]], Dict[str, Any]],
    separator: str = ';',
    encoding: str = 'utf-8',
    index: bool = False
) -> Dict[str, str]:
    """
    Salva dados estruturados (lista de dicionários ou dicionário) em um arquivo CSV.
    Ideal para persistir resultados de análises ou dados processados por agentes.
    Retorna um dicionário com status e o caminho do arquivo salvo.
    """
    tool_logger.info(
        f"Iniciando salvamento de dados em CSV para: {output_path}")

    if data is None:
        msg = "Nenhum dado (parâmetro 'data') foi fornecido para salvar no CSV."
        tool_logger.error(msg)
        return {"status": "erro_dados_ausentes", "message": f"Erro Crítico: {msg}"}

    try:
        # Tenta criar DataFrame. Se 'data' for uma lista de dicts, funciona bem.
        # Se 'data' for um dict no formato {'col': [valores]}, também funciona.
        df = pd.DataFrame(data)

        if df.empty:
            # Não necessariamente um erro, mas um aviso. O agente pode ter produzido um resultado vazio.
            msg = "O DataFrame gerado a partir dos dados fornecidos está vazio. Nenhum CSV será salvo a menos que seja intencional."
            tool_logger.warning(msg)
            # Decide se quer salvar um CSV vazio ou retornar um aviso.
            # Por ora, vamos considerar um aviso e não salvar, mas retornar o status.
            # Se quiser salvar um CSV vazio, descomente as linhas de salvamento abaixo e ajuste a mensagem.
            # output_dir = os.path.dirname(output_path)
            # if output_dir and not os.path.exists(output_dir):
            #     os.makedirs(output_dir, exist_ok=True)
            # df.to_csv(output_path, sep=separator, encoding=encoding, index=index)
            # success_msg = f"Aviso: DataFrame vazio. Arquivo CSV (vazio) salvo em '{output_path}'."
            # tool_logger.info(success_msg)
            # return {"status": "aviso_df_vazio", "message": success_msg, "file_path": output_path}
            return {"status": "aviso_df_vazio", "message": msg}

        output_dir = os.path.dirname(output_path)
        # Garante que o diretório de output exista, criando-o se necessário
        # Verifica se output_dir não é uma string vazia
        if output_dir and not os.path.exists(output_dir):
            tool_logger.info(f"Criando diretório de saída: {output_dir}")
            os.makedirs(output_dir, exist_ok=True)

        df.to_csv(output_path, sep=separator, encoding=encoding, index=index)

        success_msg = (
            f"Dados salvos em CSV com {df.shape[0]} linhas e {df.shape[1]} colunas em '{output_path}'."
        )
        tool_logger.info(success_msg)
        return {"status": "sucesso", "message": f"Sucesso: {success_msg}", "file_path": output_path}

    except ValueError as ve:  # Erro comum se 'data' não for compatível com pd.DataFrame()
        error_msg = f"Erro de valor ao tentar converter 'data' para DataFrame. Verifique o formato dos dados. Detalhe: {ve}"
        tool_logger.error(error_msg, exc_info=True)
        return {"status": "erro_conversao_dataframe", "message": f"Erro Crítico: {error_msg}"}
    except Exception as e:
        error_msg = f"Erro inesperado ao salvar CSV em '{output_path}': {e}"
        tool_logger.error(error_msg, exc_info=True)
        return {"status": "erro_inesperado_salvar", "message": f"Erro Crítico: {error_msg}"}
