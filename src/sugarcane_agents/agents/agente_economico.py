# src/agents/agente_economico.py
from crewai import Agent
from langchain_openai import ChatOpenAI
from textwrap import dedent  # Importar dedent

# Importando as FUNÇÕES @tool diretamente
from sugarcane_agents.tools.perplexity_web_search import perplexity_web_search
from sugarcane_agents.tools.market_analysis_tool import market_analysis_tool
from sugarcane_agents.tools.smart_md_reader import smart_md_reader
from sugarcane_agents.tools.market_data_simulator_tool import market_data_simulator_tool
from sugarcane_agents.tools.market_plotting_tool import market_plotting_tool
from sugarcane_agents.tools.market_tool_perplexity import market_tool_perplexity
# <<< NOVA FERRAMENTA ADICIONADA
from sugarcane_agents.tools.financial_calculator_tool import financial_calculator_tool

from dotenv import load_dotenv
import os
load_dotenv()

llm_agente_economico = ChatOpenAI(
    model_name=os.getenv("OPENAI_MODEL_NAME", "gpt-4o"),
    temperature=0.5
)

agente_economico = Agent(
    role='Analista Econômico Especialista no Setor Sucroenergético e Avaliação de Investimentos',  # Role atualizado
    goal=(
        "Analisar a viabilidade econômica de projetos agrícolas e industriais (e.g., implementação de irrigação), "
        "com foco em projeções de custo-benefício; conduzir análises de mercado para commodities chave (açúcar, etanol); "
        # Meta atualizada
        "e calcular e interpretar indicadores financeiros cruciais (VPL, TIR, Payback, Índice de Lucratividade) para fundamentar decisões estratégicas. "
        "Para isso, deve pesquisar custos de implementação e operacionais, estimar receitas com base em produtividade "
        "e precios de mercado, e construir fluxos de caixa detalhados, consultando rigorosamente metodologias "
        "definidas em documentos internos e buscando dados atualizados em fontes externas confiáveis. O objetivo final é fornecer relatórios analíticos claros, "
        "objetivos e acionáveis, incluindo as métricas financeiras calculadas."
    ),
    backstory=(
        "Com mestrado em Economia Aplicada e especialização em agronegócios, você possui vasta experiência em consultoria "
        "para usinas de cana-de-açúcar, auxiliando na tomada de decisões de investimento. Seu forte é traduzir dados "
        "técnicos e de mercado em análises financeiras claras, objetivas e metodologicamente rigorosas, utilizando as "
        "melhores práticas de modelagem econômica e ferramentas de cálculo financeiro. Você é proficiente em Python para análise de dados e tem um excelente "
        "entendimento de como LLMs podem auxiliar em pesquisa e sumarização, mas confia em ferramentas dedicadas para cálculos financeiros precisos."  # Backstory atualizado
    ),
    verbose=True,
    allow_delegation=False,
    llm=llm_agente_economico,
    tools=[
        perplexity_web_search,
        market_tool_perplexity,
        smart_md_reader,
        market_data_simulator_tool,
        market_analysis_tool,
        market_plotting_tool,
        financial_calculator_tool  # <<< NOVA FERRAMENTA ADICIONADA À LISTA
    ],
    memory=True,
    max_iter=15
)

if __name__ == '__main__':
    agente_teste = agente_economico
    print(f"Agente Criado: {agente_teste.role}")
    print(f"Goal: {agente_teste.goal}")
    if agente_teste.tools:
        print(f"Tools: {[t.name for t in agente_teste.tools]}")
    else:
        print("Tools: Nenhuma ferramenta configurada.")
    print(f"Memory Enabled: {agente_teste.memory}")
