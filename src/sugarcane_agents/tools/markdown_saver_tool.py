# src/sugarcane_agents/tools/markdown_saver_tool.py
from crewai.tools import tool
from typing import Optional, Dict
from datetime import datetime
from pathlib import Path
import re
import logging

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("Markdown Content Saver Tool")
def markdown_saver_tool(
    markdown_content: str,
    output_folder: str,
    filename_base: Optional[str] = "relatorio_gerado"
) -> Dict[str, str]:
    """
    Salva uma string de conteúdo Markdown em um arquivo .md dentro de uma pasta especificada.
    O nome do arquivo é gerado usando um nome base fornecido (ou um default) e um timestamp
    para garantir unicidade e facilitar o versionamento.

    Args:
        markdown_content (str): O texto em formato Markdown a ser salvo no arquivo.
        output_folder (str): O caminho para a pasta onde o arquivo .md será salvo.
                             O diretório será criado se não existir.
        filename_base (Optional[str]): Uma base para o nome do arquivo (ex: "relatorio_clima").
                                       Um timestamp será adicionado a este nome base.
                                       Default: "relatorio_gerado".

    Returns:
        Dict[str, str]: Um dicionário contendo o status da operação ("sucesso" ou "erro"),
                        uma mensagem descritiva e o caminho completo do arquivo salvo em caso de sucesso.
    """
    tool_logger.info(
        f"Iniciando salvamento de conteúdo Markdown. Pasta de saída: '{output_folder}', Base do nome: '{filename_base}'.")

    # String vazia é um conteúdo válido, mas talvez não desejável. None não.
    if not markdown_content:
        msg = "Conteúdo Markdown está ausente (None). Nada para salvar."
        # Alterado para warning, pois um arquivo vazio pode ser criado se content for ""
        tool_logger.warning(msg)
        # Pode optar por erro se None for inaceitável
        return {"status": "aviso_conteudo_ausente", "message": f"Aviso: {msg}"}

    if not output_folder:
        msg = "Pasta de saída ('output_folder') não foi especificada."
        tool_logger.error(msg)
        return {"status": "erro_path_ausente", "message": f"Erro Crítico: {msg}"}

    try:
        output_path_obj = Path(output_folder)
        # Cria o diretório de forma segura
        output_path_obj.mkdir(parents=True, exist_ok=True)
        tool_logger.info(
            f"Diretório de saída '{output_path_obj}' verificado/criado.")

        # Sanitiza o nome base do arquivo de forma mais robusta
        # Garante que não seja None
        name_base_sanitized = filename_base or "relatorio_markdown"
        name_base_sanitized = str(name_base_sanitized).strip().lower()
        # Substitui espaços por underscore
        name_base_sanitized = re.sub(r'\s+', '_', name_base_sanitized)
        # Remove caracteres não alfanuméricos exceto _ e -
        name_base_sanitized = re.sub(r'[^\w\-.]', '', name_base_sanitized)
        name_base_sanitized = name_base_sanitized[:50] if len(
            name_base_sanitized) > 50 else name_base_sanitized
        if not name_base_sanitized:  # Se ficou vazio após sanitização
            name_base_sanitized = "documento_markdown"

        # Formato de timestamp mais comum em nomes de arquivo
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        filename = f"{name_base_sanitized}_{timestamp}.md"
        full_file_path = output_path_obj / filename

        with open(full_file_path, "w", encoding="utf-8") as f:
            f.write(markdown_content)

        msg = f"Conteúdo Markdown salvo com sucesso em: '{str(full_file_path)}'."
        tool_logger.info(msg)
        return {"status": "sucesso", "message": f"Sucesso: {msg}", "file_path": str(full_file_path)}

    except IOError as e:
        error_msg = f"Erro de I/O (Entrada/Saída) ao tentar salvar o arquivo Markdown em '{output_folder}/{filename_base}': {e}"
        tool_logger.error(error_msg, exc_info=True)
        return {"status": "erro_io", "message": f"Erro Crítico: {error_msg}"}
    except Exception as e:
        error_msg = f"Erro inesperado ao tentar salvar o arquivo Markdown em '{output_folder}/{filename_base}': {e}"
        tool_logger.error(error_msg, exc_info=True)
        return {"status": "erro_inesperado_salvar", "message": f"Erro Crítico: {error_msg}"}
