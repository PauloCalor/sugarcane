from crewai import Agent
from langchain_openai import ChatOpenAI  # Correto
from textwrap import dedent  # Correto

# --- Importação das Ferramentas Customizadas (Funções @tool) ---
# Estas importações estão corretas, assumindo que os nomes das funções
# nos arquivos .py correspondem aos nomes importados aqui.

# Ferramentas de manipulação e leitura de dados
from sugarcane_agents.tools.csv_loader_tool import csv_loader_tool
from sugarcane_agents.tools.advanced_csv_tool import advanced_csv_tool
from sugarcane_agents.tools.data_summary_tool import data_summary_tool

# Ferramentas de Análise Estatística e EDA
from sugarcane_agents.tools.descriptive_statistics_tool import descriptive_statistics_tool
from sugarcane_agents.tools.correlation_analysis_tool import correlation_analysis_tool
from sugarcane_agents.tools.distribution_analysis_tool import distribution_analysis_tool
from sugarcane_agents.tools.simple_time_series_trend_tool import simple_time_series_trend_tool

# Ferramentas de Visualização
# Nome da função como definido
from sugarcane_agents.tools.agricultural_plotting_tool import agricultural_plotting_tool

# Ferramentas de Consulta e Persistência
from sugarcane_agents.tools.smart_md_reader import smart_md_reader
from sugarcane_agents.tools.rag_tool import rag_tool
from sugarcane_agents.tools.markdown_saver_tool import markdown_saver_tool
from sugarcane_agents.tools.csv_saver_tool import csv_saver_tool
from sugarcane_agents.tools.json_saver_tool import json_saver_tool
from crewai_tools import CodeInterpreterTool

from dotenv import load_dotenv
import os
load_dotenv()

llm_analista_dados = ChatOpenAI(
    model_name=os.getenv("OPENAI_MODEL_NAME", "gpt-4o"),
    temperature=0.4
)

# Instanciações _instance foram corretamente REMOVIDAS para funções @tool

analista_dados_agent = Agent(
    role='Analista de Dados Sênior especialista no Setor Agrícola e Sucroenergético',
    goal=dedent("""
        Conduzir análises exploratórias de dados (EDA) aprofundadas sobre datasets agrícolas,
        descobrindo padrões, identificando anomalias, testando hipóteses e extraindo insights acionáveis.
        Você deve ser capaz de:
        - Carregar, inspecionar e entender a estrutura inicial de conjuntos de dados CSV usando csv_loader_tool ou advanced_csv_tool.
        - Realizar análises estatísticas descritivas detalhadas com descriptive_statistics_tool.
        - Analisar e visualizar a distribuição de variáveis chave com distribution_analysis_tool.
        - Calcular e visualizar correlações entre variáveis numéricas com correlation_analysis_tool.
        - Identificar e plotar tendências temporais anuais simples com simple_time_series_trend_tool.
        - Gerar visualizações gráficas apropriadas (histogramas, boxplots, scatter plots) para ilustrar suas descobertas, utilizando a agricultural_plotting_tool.
        - Utilizar a documentação do projeto (via smart_md_reader) e bases de conhecimento (via rag_tool) para contextualizar as análises.
        - Consolidar e comunicar suas descobertas de forma clara e eficaz em relatórios Markdown (usando markdown_saver_tool)
          e salvar artefatos de dados (CSVs com csv_saver_tool, JSONs com json_saver_tool) de forma organizada.
        Seu trabalho é fundamental para preparar a base para modelagem preditiva ou tomada de decisão estratégica,
        fornecendo uma compreensão profunda dos dados.
    """),
    backstory=dedent("""
        Com um olhar analítico aguçado, formação robusta em estatística e ciência de dados, e vasta experiência
        no setor agrícola e sucroenergético, você é o especialista designado para transformar dados complexos de campo
        e operacionais em conhecimento claro e estratégico. Você domina o uso de ferramentas analíticas para
        explorar, analisar e visualizar grandes volumes de dados, identificando tendências sutis, padrões de distribuição
        e correlações significativas. Seu objetivo principal é prover a inteligência analítica detalhada que embasa
        as decisões da usina e fornece insights valiosos para os Cientistas de Dados e Gestores Agronômicos.
        Você é proficiente em documentar suas análises de forma meticulosa e seguir as instruções das tasks à risca,
        especialmente no que tange aos formatos de output e caminhos de salvamento.
    """),
    verbose=True,
    allow_delegation=False,
    llm=llm_analista_dados,
    tools=[
        # Carregamento e Sumarização Inicial
        csv_loader_tool,
        advanced_csv_tool,
        data_summary_tool,

        # Análise Estatística
        descriptive_statistics_tool,
        correlation_analysis_tool,
        distribution_analysis_tool,
        simple_time_series_trend_tool,

        # Visualização
        agricultural_plotting_tool,

        # Consulta e Contexto
        smart_md_reader,
        rag_tool,

        # Persistência de Resultados
        markdown_saver_tool,
        csv_saver_tool,
        json_saver_tool,
        CodeInterpreterTool(),
    ],
    memory=True,
    max_iter=20
)

if __name__ == '__main__':
    print(f"Agente Criado: {analista_dados_agent.role}")
    print(f"Goal: {analista_dados_agent.goal}")

    if analista_dados_agent.tools:
        print(f"Tools ({len(analista_dados_agent.tools)}):")
        for t_obj in analista_dados_agent.tools:
            print(f"  - {t_obj.name} (função: {t_obj.__name__})")
    else:
        print("Tools: Nenhuma ferramenta configurada.")

    # Renomeado para evitar conflito com 'advanced_csv_tool' se fosse o nome da var
    found_csv_tool = False
    if analista_dados_agent.tools:
        for t_obj in analista_dados_agent.tools:
            if t_obj == advanced_csv_tool:  # Compara a referência da função importada
                print(
                    f"\nA ferramenta '{t_obj.__name__}' (Nome CrewAI: '{t_obj.name}') está na lista do agente.")
                found_csv_tool = True
                break

    if not found_csv_tool:
        print("\nA ferramenta 'advanced_csv_tool' NÃO foi encontrada na lista do agente.")

    print(
        f"LLM Config: Model={analista_dados_agent.llm.model_name}, Temp={analista_dados_agent.llm.temperature}")
    print(f"Memory Enabled: {analista_dados_agent.memory}")
    print(f"Max Iterations: {analista_dados_agent.max_iter}")
