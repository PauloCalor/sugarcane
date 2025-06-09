# src/sugarcane_agents/tools/advanced_csv_tool.py
from crewai.tools import tool
import pandas as pd
from pathlib import Path
import os
import logging
from typing import Optional, List, Dict, Any, Union
import re
from datetime import datetime

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("Advanced CSV Data Tool")
def advanced_csv_tool(
    file_path: str,
    operation: str,
    output_path: Optional[str] = None,
    filter_query: Optional[str] = None,
    column_name: Optional[str] = None,
    include_value_counts_for_columns: Optional[List[str]] = None,
    max_unique_for_value_counts: int = 20,
    top_n_rows_sample: int = 5
) -> Dict[str, Any]:
    """
    Executa operações avançadas em arquivos CSV, como obter um resumo detalhado,
    filtrar dados, obter valores únicos e exportar. A operação é definida pelo
    parâmetro 'operation'. Retorna um dicionário estruturado com o resultado.
    Operações disponíveis: 'get_summary', 'filter_data', 'get_unique_values', 'export_data'.
    """


def smart_md_reader(  # Nome da função Python
    directory: str = "docs/",  # Diretório default para os documentos
    # Palavra-chave para filtrar o conteúdo
    keyword_query: Optional[str] = None,
    max_results: int = 5  # Número máximo de documentos a serem retornados
) -> Dict[str, Any]:  # Padronizado para retornar um dicionário
    """
    Lê e processa arquivos Markdown de um diretório, extraindo conteúdo e metadados.
    A ferramenta busca por arquivos .md, filtra opcionalmente por uma palavra-chave,
    extrai tags (definidas em comentários HTML como ),
    datas de atualização (procurando por padrões como 'Atualizado em: YYYY-MM-DD'),
    e um snippet do conteúdo. Retorna um resumo formatado dos documentos encontrados.

    Args:
        directory (str): O diretório onde os arquivos Markdown (.md) estão localizados.
                         A busca é recursiva. Default: "docs/".
        keyword_query (Optional[str]): Uma palavra-chave opcional para filtrar os documentos.
                                       Apenas documentos contendo esta palavra-chave (case-insensitive)
                                       serão processados. Se None, todos os documentos são considerados.
        max_results (int): O número máximo de documentos a serem incluídos no resumo. Default: 5.

    Returns:
        Dict[str, Any]: Um dicionário contendo:
            - "status" (str): "sucesso", "erro_diretorio", "erro_listagem", "aviso_nenhum_arquivo", "aviso_nenhum_resultado_filtro".
            - "message" (str): Mensagem descritiva do resultado.
            - "processed_documents" (Optional[List[Dict[str, Any]]]): Lista de dicionários, cada um representando
                                                                    um documento processado com 'file_name', 'path',
                                                                    'tags', 'updated_date', e 'snippet'.
            - "summary_text" (Optional[str]): O resumo textual formatado dos documentos encontrados.
            - "total_files_scanned" (int): Número total de arquivos .md encontrados no diretório.
            - "total_results_returned" (int): Número de resultados efetivamente retornados após filtro e max_results.
    """
    tool_logger.info(
        f"Iniciando leitura inteligente de Markdown. Diretório: '{directory}', Query: '{keyword_query}', Max Results: {max_results}")

    dir_path = Path(directory)
    if not dir_path.is_dir():
        msg = f"Diretório '{directory}' não encontrado ou não é um diretório válido."
        tool_logger.error(msg)
        return {"status": "erro_diretorio", "message": f"Erro Crítico: {msg}"}

    try:
        # Usando pathlib para glob para consistência e robustez
        md_files = list(dir_path.glob("**/*.md"))
        tool_logger.info(
            f"Encontrados {len(md_files)} arquivos .md em '{directory}' (recursivamente).")
    except Exception as e:
        msg = f"Erro ao listar arquivos no diretório '{directory}': {e}"
        tool_logger.error(msg, exc_info=True)
        return {"status": "erro_listagem_arquivos", "message": f"Erro Crítico: {msg}"}

    if not md_files:
        msg = f"Nenhum arquivo Markdown (.md) encontrado em '{directory}'."
        tool_logger.warning(msg)
        return {"status": "aviso_nenhum_arquivo_md", "message": msg, "processed_documents": [], "summary_text": msg, "total_files_scanned": 0, "total_results_returned": 0}

    # Alterado para Any para acomodar lista de tags
    processed_results: List[Dict[str, Any]] = []

    for file_path_obj in md_files:
        try:
            with open(file_path_obj, 'r', encoding='utf-8') as f:
                content = f.read()

            if keyword_query and keyword_query.lower() not in content.lower():
                continue  # Pula este arquivo se não contiver a palavra-chave

            tags = _extract_tags(content)
            updated_date = _extract_update_date(content)
            snippet = _extract_snippet(content, keyword_query)

            processed_results.append({
                "file_name": file_path_obj.name,
                # Converte Path para string para o output
                "path": str(file_path_obj),
                "tags": tags,  # Já é uma List[str]
                "updated_date": updated_date,  # Pode ser None
                "snippet": snippet.strip(),
            })

            if len(processed_results) >= max_results:
                tool_logger.info(
                    f"Limite de {max_results} resultados atingido.")
                break
        except Exception as e:
            tool_logger.error(
                f"Erro ao processar o arquivo '{str(file_path_obj)}': {e}", exc_info=True)
            # Adiciona informação sobre o erro ao invés de pular silenciosamente ou quebrar
            processed_results.append({
                "file_name": file_path_obj.name,
                "path": str(file_path_obj),
                "error_processing": str(e)
            })
            # Ainda respeita max_results mesmo com erro
            if len(processed_results) >= max_results:
                break

    if not processed_results:
        msg = (
            f"Nenhum arquivo Markdown contendo '{keyword_query}' foi encontrado e processado com sucesso em '{directory}'."
            if keyword_query else "Nenhum arquivo Markdown foi processado com sucesso em '{directory}'."
        )
        tool_logger.warning(msg)
        return {"status": "aviso_nenhum_resultado_filtro", "message": msg, "processed_documents": [], "summary_text": msg, "total_files_scanned": len(md_files), "total_results_returned": 0}

    # Geração do resumo textual para o agente
    output_summary_text = f"📑 Documentos Markdown Encontrados (retornando {len(processed_results)} de {len(md_files)} escaneados, máx. {max_results} resultados):\n"
    output_summary_text += "------------------------------------------------------------\n"
    for res_item in processed_results:
        if "error_processing" in res_item:
            output_summary_text += f"📄 Arquivo: {res_item['file_name']} (Erro ao processar: {res_item['error_processing']})\n"
        else:
            output_summary_text += f"📄 Arquivo: {res_item['file_name']}\n"
            output_summary_text += f"   Caminho: {res_item['path']}\n"
            output_summary_text += f"   Tags: {', '.join(res_item['tags']) if res_item['tags'] else 'Nenhuma'}\n"
            output_summary_text += f"   Atualizado em: {res_item['updated_date'] or 'Não especificado'}\n"
            output_summary_text += f"   Trecho relevante:\n     \"{res_item['snippet']}\"\n"
        output_summary_text += "------------------------------------------------------------\n"

    if len(md_files) > len(processed_results) and len(processed_results) == max_results:
        output_summary_text += f"\nℹ️ Mais {len(md_files) - len(processed_results)} arquivos foram escaneados no total, mas os resultados foram limitados a {max_results}."

    tool_logger.info(
        f"Leitura inteligente de Markdown concluída. {len(processed_results)} documentos sumarizados.")
    return {
        "status": "sucesso",
        "message": f"{len(processed_results)} documentos Markdown processados e sumarizados.",
        # Lista de dicionários com os detalhes
        "processed_documents": processed_results,
        "summary_text": output_summary_text.strip(),  # O texto formatado para o LLM
        "total_files_scanned": len(md_files),
        "total_results_returned": len(processed_results)
    }

# As funções auxiliares _extract_tags, _extract_update_date, _extract_snippet
# são as mesmas que você forneceu e parecem boas.
# Elas precisam estar definidas neste arquivo ou importadas se estiverem em um utilitário.


def _extract_tags(content: str) -> List[str]:
    match = re.search(r"", content, re.IGNORECASE)
    if match:
        tags_str = match.group(1)
        return [tag.strip() for tag in tags_str.split(',') if tag.strip()]
    return []


def _extract_update_date(content: str) -> Optional[str]:
    patterns = [
        # YYYY-MM-DD
        r"(?:Atualizado em|Updated at|Data):\s*(\d{4}-\d{2}-\d{2})",
        # DD/MM/YYYY
        r"(?:Atualizado em|Updated at|Data):\s*(\d{2}/\d{2}/\d{4})"
    ]
    for pattern in patterns:
        match = re.search(pattern, content, re.IGNORECASE)
        if match:
            date_str = match.group(1)
            try:  # Tenta normalizar para YYYY-MM-DD
                # Usar re.fullmatch para garantir que toda a string é a data
                if re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_str):
                    return datetime.strptime(date_str, "%Y-%m-%d").strftime("%Y-%m-%d")
                elif re.fullmatch(r"\d{2}/\d{2}/\d{4}", date_str):
                    return datetime.strptime(date_str, "%d/%m/%Y").strftime("%Y-%m-%d")
                # Se não corresponder a nenhum formato conhecido para conversão, retorna a string original
                tool_logger.debug(
                    f"Formato de data '{date_str}' não reconhecido para normalização, retornando como string.")
                return date_str
            except ValueError:
                tool_logger.warning(
                    f"Valor de data '{date_str}' encontrado mas não pôde ser parseado, retornando como string.")
                return date_str  # Retorna a string original se o parsing falhar
    return None  # Nenhuma data encontrada


def _extract_snippet(content: str, keyword_query: Optional[str]) -> str:
    # Limpa múltiplos espaços/quebras de linha para um snippet mais limpo
    cleaned_content = re.sub(r'\s+', ' ', content).strip()

    if keyword_query:
        try:
            # Busca case-insensitive
            match = re.search(re.escape(keyword_query),
                              cleaned_content, re.IGNORECASE)
            if match:
                idx = match.start()
                # Ajusta o início e o fim para tentar centralizar a keyword no snippet
                start = max(0, idx - 100)
                end = min(len(cleaned_content), idx + len(keyword_query) + 150)
                snippet = cleaned_content[start:end]

                # Adiciona "..." de forma mais inteligente
                if start > 0:
                    # Encontra o primeiro espaço antes do início do snippet para não cortar palavras
                    first_space_before = cleaned_content.rfind(' ', 0, start)
                    if first_space_before != -1 and start - first_space_before < 20:  # Evita "..." muito longe
                        snippet = cleaned_content[first_space_before+1:end]
                    snippet = "... " + snippet.lstrip()

                if end < len(cleaned_content):
                    # Encontra o último espaço depois do fim do snippet
                    last_space_after = cleaned_content.find(' ', end)
                    if last_space_after != -1 and last_space_after - end < 20:
                        # Corta para incluir até o espaço
                        snippet = snippet[:end-start-(end-last_space_after)]
                    snippet = snippet.rstrip() + " ..."
                return snippet.strip()
        except Exception as e_snippet:
            tool_logger.warning(
                f"Erro ao extrair snippet com keyword '{keyword_query}': {e_snippet}. Retornando snippet padrão.")
            # Fallback para snippet padrão se a lógica da keyword falhar

    # Snippet padrão (primeiros N caracteres)
    default_snippet_len = 300
    if len(cleaned_content) > default_snippet_len:
        # Tenta cortar em um espaço para não quebrar palavras
        cut_point = cleaned_content.rfind(' ', 0, default_snippet_len)
        if cut_point == -1 or cut_point < default_snippet_len / 2:  # Se não achar espaço ou achar muito no início
            cut_point = default_snippet_len
        return cleaned_content[:cut_point].strip() + "..."
    return cleaned_content  # Retorna o conteúdo limpo se for menor que o snippet
