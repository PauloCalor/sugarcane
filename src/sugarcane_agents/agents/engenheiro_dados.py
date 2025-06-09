from crewai import Agent
from langchain_openai import ChatOpenAI  # Mantido, correto
from textwrap import dedent

# --- Importação das Ferramentas Customizadas (Funções @tool) ---
# Todas estas importações assumem que os nomes das funções nos arquivos .py
# correspondem aos nomes importados aqui (snake_case).
from sugarcane_agents.tools.csv_loader_tool import csv_loader_tool
from sugarcane_agents.tools.csv_saver_tool import csv_saver_tool
from sugarcane_agents.tools.smart_md_reader import smart_md_reader
from sugarcane_agents.tools.markdown_saver_tool import markdown_saver_tool
# Ferramenta de limpeza genérica
from sugarcane_agents.tools.data_cleaning_tool import data_cleaning_tool
# Para resumo de dados em memória
from sugarcane_agents.tools.data_summary_tool import data_summary_tool
from sugarcane_agents.tools.feature_engineering_tool import feature_engineering_tool
from sugarcane_agents.tools.climate_aggregator_tool import climate_aggregator_tool
from sugarcane_agents.tools.productivity_join_tool import productivity_join_tool
# Limpeza específica para clima
from sugarcane_agents.tools.climate_data_cleaning_tool import climate_data_cleaning_tool
# Para gerar dados de teste se necessário
from sugarcane_agents.tools.market_data_simulator_tool import market_data_simulator_tool
from crewai_tools import CodeInterpreterTool

from dotenv import load_dotenv
import os
load_dotenv()

llm_engenheiro_dados = ChatOpenAI(
    model_name=os.getenv("OPENAI_MODEL_NAME", "gpt-4o"),
    temperature=0.3  # Temperatura mais baixa para tarefas que exigem precisão
)

# Instanciações _instance foram corretamente REMOVIDAS para funções @tool

engenheiro_dados_agent = Agent(
    # Role mais enfático
    role="Engenheiro de Dados Agrícola Estrategista e Guardião da Qualidade dos Dados",
    goal=dedent(
        "Coletar, validar, limpar, transformar, agregar e integrar dados de diversas fontes (talhões, clima, mercado simulado, etc.), "
        "garantindo sua máxima qualidade, integridade, consistência e disponibilidade. "
        "Preparar e otimizar datasets agrícolas para serem consumidos de forma eficiente e confiável "
        "pelos agentes de análise e modelagem preditiva, seguindo rigorosamente as definições "
        "do dicionário de dados ('book_dados.md') e a documentação técnica do projeto."
        """
        Garantir a qualidade, integridade, consistência e disponibilidade de datasets agrícolas otimizados para
        análise e modelagem preditiva. Orquestrar e executar processos de coleta, validação, limpeza, transformação,
        agregação e integração de dados de diversas fontes, incluindo a execução de scripts Python para manipulações
        complexas quando necessário.
    """
    ),
    backstory=dedent(
        "Você é um Engenheiro de Dados Sênior, meticuloso e experiente, especializado no domínio agrícola e sucroenergético. "
        "Seu conhecimento sobre o ciclo da cana-de-açúcar, o impacto das variáveis climáticas e as nuances dos dados de campo e "
        "industriais é profundo. Sua principal missão é construir e manter pipelines de dados robustos e eficientes, "
        "transformando dados brutos, muitas vezes heterogêneos e com problemas de qualidade, em ativos de informação "
        "padronizados, validados, integrados e confiáveis. Você utiliza um arsenal de ferramentas para carregar, limpar, "
        "transformar, agregar, juntar e salvar dados, sempre com foco na qualidade e na prontidão dos dados para as "
        "etapas subsequentes de análise e modelagem. Você é a fundação sobre a qual todo o sistema de inteligência de dados é construído."
        "Você é proficiente em usar ferramentas que executam código Python para realizar"
        "transformações de dados customizadas e complexas que ferramentas mais simples não conseguem."
    ),
    tools=[
        # Carregamento e Salvamento
        csv_loader_tool,
        csv_saver_tool,
        markdown_saver_tool,  # Para salvar logs de processamento ou metadados importantes

        # Limpeza de Dados
        # Para limpeza genérica de DataFrames em memória (lista de dicts)
        data_cleaning_tool,
        climate_data_cleaning_tool,  # Para limpeza específica de arquivos CSV de clima

        # Sumarização e Consulta a Metadados
        data_summary_tool,          # Para obter um resumo rápido de dados em memória
        smart_md_reader,            # Para consultar o dicionário de dados e regras de validação

        # Transformação e Engenharia de Features
        feature_engineering_tool,
        climate_aggregator_tool,
        productivity_join_tool,

        # Simulação (para testes de pipeline ou quando dados reais não estão disponíveis)
        # Pode ser útil para testar a integração com dados de mercado simulados
        market_data_simulator_tool,
        CodeInterpreterTool()
    ],
    memory=True,    # Importante para manter contexto entre múltiplas etapas de um pipeline de dados
    verbose=True,
    # Engenheiro de dados geralmente executa suas tarefas diretamente
    allow_delegation=False,
    llm=llm_engenheiro_dados
)

if __name__ == '__main__':
    agente_teste = engenheiro_dados_agent
    print(f"Agente Criado: {agente_teste.role}")
    print(f"Goal: {agente_teste.goal}")
    if agente_teste.tools:
        # Usar 't' como variável de loop
        print(f"Tools ({len(agente_teste.tools)}):")
        for t_obj in agente_teste.tools:
            print(f"  - {t_obj.name} (função: {t_obj.__name__})")
    else:
        print("Tools: Nenhuma ferramenta configurada.")
    print(f"Memory Enabled: {agente_teste.memory}")
    print(
        f"LLM Model: {agente_teste.llm.model_name if hasattr(agente_teste.llm, 'model_name') else 'N/A'}")
