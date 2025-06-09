# src/sugarcane_agents/tools/perplexity_tool.py
import os
import requests
from datetime import datetime
from dotenv import load_dotenv
from typing import Literal, Dict, Any
from crewai.tools import tool
import logging

load_dotenv()

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("Perplexity Web Research Tool")
def perplexity_web_search(
    query: str,
    focus: Literal["agricultura", "clima", "mercado",
                   "geral", "tecnologia", "ciencia"] = "agricultura"
) -> Dict[str, Any]:
    """
    Realiza uma pesquisa na web utilizando a API da Perplexity AI para obter informações
    e insights sobre um tópico específico ('query'), com um contexto ou 'focus' opcional.
    A ferramenta é capaz de simular uma resposta caso a chave da API não esteja disponível.

    Args:
        query (str): A pergunta ou tópico de pesquisa a ser enviado para a Perplexity AI.
        focus (Literal["agricultura", "clima", "mercado", "geral", "tecnologia", "ciencia"]):
                     Área de foco para refinar a pesquisa. Default: "agricultura".

    Returns:
        Dict[str, Any]: Um dicionário contendo:
            - "status" (str): "sucesso", "sucesso_simulado", "erro_configuracao", "erro_api".
            - "message" (str): Mensagem descritiva do resultado.
            - "query_details" (Dict): Detalhes da pergunta enviada (query e foco).
            - "api_response" (Optional[str]): A resposta textual da Perplexity AI (ou resposta simulada).
            - "error_detail" (Optional[str]): Detalhes adicionais em caso de erro.
    """
    tool_logger.info(
        f"Iniciando pesquisa na Perplexity. Query: '{query}', Foco: '{focus}'")

    api_key = os.getenv("PERPLEXITY_API_KEY")
    if not api_key:
        tool_logger.warning(
            "PERPLEXITY_API_KEY não configurada. Usando resposta simulada.")
        simulated_response = _simulate_perplexity_search(query, focus)
        formatted_simulated_response = _format_simulated_result_for_agent(
            simulated_response, query, focus)
        return {
            "status": "sucesso_simulado",
            "message": "API Key da Perplexity não encontrada. Resposta simulada gerada.",
            "query_details": {"query": query, "focus": focus},
            "api_response": formatted_simulated_response  # A string formatada para o agente
        }

    # Construção do prompt para a Perplexity
    # O prompt do usuário já é bem direcionado pela própria query e foco.
    # A mensagem de sistema ajuda a orientar o modelo da Perplexity.
    prompt_final = f"Com foco em {focus}, pesquise e responda sobre: {query}"
    tool_logger.info(f"Prompt final para Perplexity API: {prompt_final}")

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    payload = {
        # Verifique os modelos online mais recentes/adequados na doc da Perplexity
        "model": "pplx-7b-online",
        "messages": [
            {"role": "system", "content": "Você é um assistente de pesquisa preciso e conciso. Responda diretamente à pergunta do usuário."},
            {"role": "user", "content": prompt_final}
        ]
        # "max_tokens": 500, # Considere adicionar para controlar o tamanho da resposta
        # "temperature": 0.3 # Para respostas mais factuais
    }

    try:
        response = requests.post(
            "https://api.perplexity.ai/chat/completions",
            headers=headers,
            json=payload,
            timeout=90  # Aumentar timeout para permitir mais tempo de processamento da Perplexity
        )
        response.raise_for_status()  # Levanta erro para status 4xx/5xx

        data = response.json()

        resposta_api = "Nenhuma resposta de conteúdo encontrada na API."  # Default
        if data.get("choices") and isinstance(data["choices"], list) and len(data["choices"]) > 0:
            message_content = data["choices"][0].get(
                "message", {}).get("content")
            if message_content:
                resposta_api = message_content.strip()
            else:
                tool_logger.warning(
                    f"Resposta da API Perplexity sem conteúdo: {data}")
        else:
            tool_logger.warning(
                f"Estrutura de resposta inesperada da API Perplexity: {data}")

        tool_logger.info(
            f"Resposta recebida da Perplexity AI para query sobre '{query}'.")
        # Formatação do retorno para o agente (mantendo a estrutura que você tinha)
        formatted_response_for_agent = (
            f"🔍 Pesquisa Realizada via Perplexity\n"
            f"➡️ Pergunta Original: {query} (Foco: {focus})\n"
            f"📘 Resposta da IA:\n{resposta_api}"
        )
        return {
            "status": "sucesso",
            "message": "Consulta à Perplexity AI realizada com sucesso.",
            "query_details": {"query": query, "focus": focus, "prompt_enviado": prompt_final},
            "api_response": formatted_response_for_agent  # A string formatada
        }

    except requests.exceptions.HTTPError as http_err:
        error_detail = f"Erro HTTP {http_err.response.status_code} ao chamar API Perplexity: {http_err.response.text}"
        tool_logger.error(error_detail, exc_info=True)
        return {"status": "erro_api_http", "message": f"Erro Crítico: {error_detail}", "query_details": {"query": query, "focus": focus, "prompt_enviado": prompt_final}, "api_response": None}
    except requests.exceptions.RequestException as req_err:
        tool_logger.error(
            f"Erro de Request ao chamar API Perplexity: {req_err}", exc_info=True)
        return {"status": "erro_api_request", "message": f"Erro Crítico: {str(req_err)}", "query_details": {"query": query, "focus": focus, "prompt_enviado": prompt_final}, "api_response": None}
    except Exception as e:
        tool_logger.error(
            f"Erro inesperado ao interagir com API Perplexity: {e}", exc_info=True)
        return {"status": "erro_inesperado_api", "message": f"Erro Crítico: {str(e)}", "query_details": {"query": query, "focus": focus, "prompt_enviado": prompt_final}, "api_response": None}


# Funções auxiliares para simulação (você já as tinha)
def _simulate_perplexity_search(query: str, focus: str) -> Dict[str, Any]:
    # Adicionando mais variedade à simulação
    simulated_answers = {
        "agricultura": f"Dados simulados sobre agricultura para '{query}' indicam que o foco em {focus} é promissor, mas depende de fatores climáticos.",
        "clima": f"Simulação climática para '{query}' com foco em {focus}: prevê-se um período de chuvas irregulares.",
        "mercado": f"Análise de mercado simulada para '{query}' (foco {focus}): os preços devem permanecer estáveis com leve tendência de alta.",
        "tecnologia": f"Avanços tecnológicos simulados para '{query}' focados em {focus} incluem novas técnicas de sensoriamento remoto.",
        "ciencia": f"Pesquisa científica simulada sobre '{query}' (foco {focus}) aponta para a necessidade de mais estudos sobre X e Y.",
        "geral": f"Informação geral simulada sobre '{query}' com foco em {focus}: é um tópico complexo com múltiplas variáveis."
    }
    return {
        "query": query,
        "focus": focus,
        # Usa a resposta do foco ou a geral
        "answer": simulated_answers.get(focus, simulated_answers["geral"]),
        "timestamp": datetime.now().isoformat(),
    }

# Renomeei para ser mais claro que esta formata para o AGENTE, e o retorno da tool principal será um dict.


def _format_simulated_result_for_agent(api_response_dict: Dict[str, Any], query: str, focus: str) -> str:
    return (
        f"🔍 Pesquisa Simulada (API Key da Perplexity Ausente)\n"
        f"➡️ Pergunta Original: {query} (Foco: {focus})\n"
        f"📘 Resposta Simulada:\n{api_response_dict.get('answer')}\n"
        f"📅 Timestamp da Simulação: {api_response_dict.get('timestamp')}"
    )
