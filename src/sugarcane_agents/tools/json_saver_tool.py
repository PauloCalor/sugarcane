# src/sugarcane_agents/tools/json_saver_tool.py
from crewai.tools import tool
import json
import logging
from typing import Dict, Any
from pathlib import Path

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("JSON Data Saver Tool")
def json_saver_tool(
    data_to_save: Dict[str, Any],
    output_json_path: str
) -> Dict[str, str]:  # Padronizando o retorno para um dicionário
    """
    Salva um dicionário Python em um arquivo formatado como JSON.
    Esta ferramenta é ideal para persistir dados estruturados, resultados de análises,
    configurações ou qualquer informação que precise ser armazenada de forma legível
    e facilmente parseável por outras aplicações ou agentes.

    Args:
        data_to_save (Dict[str, Any]): O dicionário Python que será serializado e salvo como JSON.
                                       Certifique-se de que todos os valores no dicionário sejam
                                       serializáveis em JSON (tipos básicos, listas, outros dicionários).
                                       Objetos complexos ou datas podem precisar de tratamento especial
                                       (o parâmetro 'default=str' no json.dump tenta converter o que não é serializável para string).
        output_json_path (str): O caminho completo, incluindo o nome do arquivo (com extensão .json),
                                onde o arquivo JSON será salvo. O diretório será criado se não existir.

    Returns:
        Dict[str, str]: Um dicionário contendo o status da operação ("sucesso" ou "erro")
                        e uma mensagem detalhada, incluindo o caminho do arquivo em caso de sucesso.
    """
    tool_logger.info(
        f"Iniciando salvamento de dados JSON em: '{output_json_path}'.")

    if not isinstance(data_to_save, dict):
        msg = f"Os dados fornecidos para 'data_to_save' devem ser um dicionário Python. Recebido: {type(data_to_save)}."
        tool_logger.error(msg)
        return {"status": "erro_tipo_dados", "message": f"Erro Crítico: {msg}"}

    if not output_json_path:  # Verifica se o caminho não é vazio
        msg = "O caminho de saída ('output_json_path') não foi especificado."
        tool_logger.error(msg)
        return {"status": "erro_path_ausente", "message": f"Erro Crítico: {msg}"}

    if not output_json_path.lower().endswith('.json'):  # Verifica a extensão do arquivo
        msg = f"O caminho de saída '{output_json_path}' deve terminar com a extensão '.json'."
        tool_logger.error(msg)
        return {"status": "erro_extensao_invalida", "message": f"Erro Crítico: {msg}"}

    try:
        # Usando pathlib para manipulação de caminhos mais robusta
        path_obj = Path(output_json_path)
        output_dir = path_obj.parent  # Obtém o diretório pai

        # Cria o diretório de output se ele não existir
        output_dir.mkdir(parents=True, exist_ok=True)
        tool_logger.info(
            f"Diretório de saída '{output_dir}' verificado/criado.")

        with open(path_obj, 'w', encoding='utf-8') as f:
            # default=str é um fallback para tipos não serializáveis (como datetime), convertendo-os para string.
            # Pode ser útil, mas o ideal é que os dados já estejam em formatos serializáveis.
            json.dump(data_to_save, f, ensure_ascii=False,
                      indent=4, default=str)

        msg = f"Dados JSON salvos com sucesso em '{str(path_obj)}'."
        tool_logger.info(msg)
        return {"status": "sucesso", "message": f"Sucesso: {msg}", "file_path": str(path_obj)}

    except IOError as e:  # Erros relacionados à escrita do arquivo
        msg = f"Erro de I/O (Entrada/Saída) ao tentar salvar o arquivo JSON em '{output_json_path}': {e}"
        tool_logger.error(msg, exc_info=True)
        return {"status": "erro_io", "message": f"Erro Crítico: {msg}"}
    # Erros de serialização (dados não compatíveis com JSON)
    except TypeError as e:
        msg = f"Erro de tipo ao tentar serializar os dados para o formato JSON: {e}. Verifique se todos os dados são serializáveis (ex: datas podem precisar ser convertidas para string ISO)."
        tool_logger.error(msg, exc_info=True)
        return {"status": "erro_serializacao_json", "message": f"Erro Crítico: {msg}"}
    except Exception as e:  # Outros erros inesperados
        msg = f"Erro inesperado ao tentar salvar o arquivo JSON em '{output_json_path}': {e}"
        tool_logger.error(msg, exc_info=True)
        return {"status": "erro_inesperado_salvar", "message": f"Erro Crítico: {msg}"}
