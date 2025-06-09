# src/sugarcane_agents/tools/market_tool_perplexity.py
import os
import requests
from typing import Literal, Dict, Any
from crewai.tools import tool
import logging

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("Market Perplexity Insights Tool")
def market_tool_perplexity(
    commodity: str = "açúcar",
    operacao: Literal["precos", "tendencia", "projecao",
                      "noticias recentes", "analise geral"] = "precos",
    foco: Literal["mercado", "agricultura", "clima",
                  "geral", "geopolitico", "financeiro"] = "mercado",
    periodo: str = "últimos 30 dias"
) -> Dict[str, Any]:
    """
    Consulta a API da Perplexity AI para obter insights de mercado sobre uma commodity agrícola específica.
    A ferramenta constrói uma pergunta com base nos parâmetros fornecidos e retorna a resposta da IA.

    Args:
        commodity (str): A commodity a ser analisada (ex: "açúcar", "etanol", "milho"). Default: "açúcar".
        operacao (Literal["precos", "tendencia", "projecao", "noticias recentes", "analise geral"]):
                         O tipo de informação desejada. Default: "precos".
                         "noticias recentes": Busca por notícias e eventos atuais.
                         "analise geral": Solicita uma visão macro da commodity.
        foco (Literal["mercado", "agricultura", "clima", "geral", "geopolitico", "financeiro"]):
                         O aspecto principal a ser considerado na análise. Default: "mercado".
        periodo (str): O período de tempo para a análise (ex: "últimos 7 dias", "próximo trimestre",
                       "safra 2024/25"). Default: "últimos 30 dias".

    Returns:
        Dict[str, Any]: Um dicionário contendo o status da operação ("sucesso" ou "erro_api", "erro_config"),
                        a pergunta enviada à API, e a resposta da Perplexity AI em caso de sucesso.
    """
    tool_logger.info(
        f"Consultando Perplexity AI para: commodity='{commodity}', operacao='{operacao}', foco='{foco}', periodo='{periodo}'.")

    api_key = os.getenv("PERPLEXITY_API_KEY")
    if not api_key:
        msg = "API key da Perplexity (PERPLEXITY_API_KEY) não configurada nas variáveis de ambiente."
        tool_logger.error(msg)
        return {"status": "erro_configuracao", "message": f"Erro Crítico: {msg}", "query": None, "response": None}

    api_url = "https://api.perplexity.ai/chat/completions"

    # Montagem da query de forma mais natural para o LLM da Perplexity
    if operacao == "precos":
        query = f"Qual é a situação atual dos preços para {commodity} com foco em {foco} referente ao período '{periodo}'?"
    elif operacao == "tendencia":
        query = f"Quais são as tendências atuais e futuras para {commodity} considerando aspectos de {foco} para o período '{periodo}'?"
    elif operacao == "projecao":
        query = f"Quais são as projeções para {commodity} no que tange a {foco} para o período '{periodo}'?"
    elif operacao == "noticias recentes":
        query = f"Quais são as notícias e eventos mais recentes e impactantes para {commodity} relacionados a {foco} no período '{periodo}'?"
    elif operacao == "analise geral":
        query = f"Forneça uma análise geral sobre o mercado de {commodity}, considerando {foco} para o período '{periodo}'."
    # Fallback se uma operação desconhecida for passada (embora Literal deva prevenir)
    else:
        query = f"Análise sobre {commodity}, operação {operacao}, foco {foco}, período {periodo}."

    tool_logger.info(f"Query construída para Perplexity API: {query}")

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json"  # Boa prática adicionar Accept header
    }
    payload = {
        "model": "pplx-7b-online",  # ou outro modelo online disponível, ex: "pplx-8x7b-online"
        "messages": [
            {"role": "system", "content": "Você é um assistente especialista em fornecer insights concisos e factuais sobre mercados de commodities agrícolas."},
            {"role": "user", "content": query}
        ],
        # "max_tokens": 512, # Opcional: para controlar o tamanho da resposta
        # "temperature": 0.7 # Opcional: para controlar a criatividade
    }

    try:
        response = requests.post(
            api_url, headers=headers, json=payload, timeout=60)  # Adicionado timeout
        response.raise_for_status()  # Levanta HTTPError para respostas 4xx/5xx

        data = response.json()

        # Caminho mais robusto para acessar o conteúdo da resposta
        if data.get("choices") and isinstance(data["choices"], list) and len(data["choices"]) > 0:
            message_content = data["choices"][0].get(
                "message", {}).get("content")
            if message_content:
                resposta_api = message_content.strip()
            else:
                resposta_api = "API retornou uma resposta, mas sem conteúdo na mensagem."
                tool_logger.warning(f"Resposta da API sem conteúdo: {data}")
        else:
            resposta_api = "API não retornou 'choices' ou a lista estava vazia."
            tool_logger.warning(f"Resposta inesperada da API: {data}")

        tool_logger.info(
            f"Resposta recebida da Perplexity AI para a query sobre {commodity}.")
        return {
            "status": "sucesso",
            "message": "Consulta à Perplexity AI realizada com sucesso.",
            "query_enviada": query,
            "resposta_api": resposta_api
        }

    except requests.exceptions.HTTPError as http_err:
        error_detail = f"HTTP error: {http_err.response.status_code} - {http_err.response.text}"
        tool_logger.error(
            f"Erro HTTP ao chamar a API da Perplexity: {error_detail}", exc_info=True)
        return {"status": "erro_api_http", "message": f"Erro Crítico: {error_detail}", "query": query, "response": None}
    # Outros erros de request (conexão, timeout, etc.)
    except requests.exceptions.RequestException as req_err:
        tool_logger.error(
            f"Erro de Request ao chamar a API da Perplexity: {req_err}", exc_info=True)
        return {"status": "erro_api_request", "message": f"Erro Crítico: {str(req_err)}", "query": query, "response": None}
    # Captura genérica para outros erros inesperados (ex: parsing do JSON)
    except Exception as e:
        tool_logger.error(
            f"Erro inesperado ao interagir com a API da Perplexity ou processar sua resposta: {e}", exc_info=True)
        return {"status": "erro_inesperado_api", "message": f"Erro Crítico: {str(e)}", "query": query, "response": None}
