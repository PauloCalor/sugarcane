from crewai import Agent
from langchain_openai import ChatOpenAI  # Correto
from textwrap import dedent  # Correto
from crewai_tools import CodeInterpreterTool

# --- Importação das Ferramentas Customizadas (Funções @tool) ---
# Todas estas importações assumem que os nomes das funções nos arquivos .py
# correspondem aos nomes importados aqui (snake_case).
from sugarcane_agents.tools.pycaret_tool import train_evaluate_pycaret_model_tool, predict_with_pycaret_model_tool
from sugarcane_agents.tools.advanced_csv_tool import advanced_csv_tool
# Para resumo rápido de dados em memória
from sugarcane_agents.tools.data_summary_tool import data_summary_tool
from sugarcane_agents.tools.csv_saver_tool import csv_saver_tool
from sugarcane_agents.tools.json_saver_tool import json_saver_tool
from sugarcane_agents.tools.markdown_saver_tool import markdown_saver_tool
from sugarcane_agents.tools.simple_time_series_trend_tool import simple_time_series_trend_tool
from sugarcane_agents.tools.csv_loader_tool import csv_loader_tool
# Nome da função como definido
from sugarcane_agents.tools.agricultural_plotting_tool import agricultural_plotting_tool

# A PlottingTool está comentada, mas se for usada, deve seguir o mesmo padrão:
# from sugarcane_agents.tools.plotting_tool import agricultural_plotting_tool # Exemplo de nome de função

from dotenv import load_dotenv  # Correto
import os  # Correto
load_dotenv()  # Correto

# Configuração do LLM (pode ser o mesmo para ambos os agentes ou diferentes)
llm_agentes_ciencia_dados = ChatOpenAI(  # Nome do LLM um pouco mais genérico
    model_name=os.getenv("OPENAI_MODEL_NAME", "gpt-4o"),
    temperature=0.2  # Baixa temperatura para precisão na ciência de dados e escrita técnica
)

cientista_dados_agent = Agent(
    # Ligeiramente mais específico
    role="Cientista de Dados Especialista em AutoML com PyCaret no Setor Sucroenergético",
    goal=(
        "Desenvolver, treinar, avaliar rigorosamente e implementar modelos preditivos de machine learning "
        "de alta performance utilizando PyCaret para resolver problemas complexos no setor sucroenergético, "
        "com foco principal na predição de TCH (Toneladas de Cana por Hectare) e ATR (Açúcares Totais Recuperáveis). "
        "Realizar análises de tendências temporais e sumarizações de dados quando necessário para embasar a modelagem. "
        "Gerar artefatos de modelo (arquivos .pkl), métricas de avaliação e insights para o processo de escrita de relatórios."
    ),
    backstory=(
        "Você é um Cientista de Dados Sênior com Ph.D. e vasta experiência na aplicação de técnicas de AutoML, "
        "especialmente com a biblioteca PyCaret, para otimizar a produção agrícola e industrial no setor sucroenergético. "
        "Sua expertise reside em transformar dados agronômicos e de processo em insights acionáveis e modelos preditivos robustos. "
        "Você é extremamente meticuloso com a qualidade dos dados de entrada para modelagem, validação de modelos "
        "e busca sempre a melhor performance e explicabilidade dos modelos. Você colabora com o Engenheiro de Dados "
        "para garantir que os dados estejam no formato ideal."
    ),
    tools=[
        # Ferramentas principais de Modelagem
        train_evaluate_pycaret_model_tool,
        predict_with_pycaret_model_tool,

        # Ferramentas de Suporte à Análise e Manipulação de Dados
        advanced_csv_tool,        # Para inspeção, carregamento ou filtros rápidos de CSVs
        # Para obter um resumo rápido de DataFrames em memória (lista de dicts)
        data_summary_tool,
        # Para análises de tendência que podem informar a modelagem
        simple_time_series_trend_tool,

        # Ferramentas de Persistência (o cientista pode precisar salvar resultados intermediários)
        json_saver_tool,          # Para salvar métricas ou configurações de modelo
        csv_saver_tool,           # Para salvar datasets pré-processados ou resultados tabulares
        markdown_saver_tool,       # Para salvar notas ou resumos rápidos
        csv_loader_tool,        # Para carregar datasets CSV que serão usados na modelagem
        # Para gerar plots simples de análise exploratória (se necessário)
        agricultural_plotting_tool,
        CodeInterpreterTool(),  # Para executar scripts Python complexos se necessário


        # agricultural_plotting_tool # Se o cientista precisar gerar plots específicos não cobertos pelo PyCaret
    ],
    verbose=True,
    memory=True,
    llm=llm_agentes_ciencia_dados,  # Usando o LLM definido
    allow_delegation=False  # Cientista foca em executar suas tarefas de modelagem
)

report_writer_agent = Agent(
    # Mais específico
    role="Escritor Técnico Especialista em Relatórios de Ciência de Dados Agrícolas",
    goal=(
        "Compilar os resultados complexos e os artefatos gerados pelos modelos de machine learning "
        "(métricas, detalhes de implementação, caminhos de plots, tipo de modelo) em relatórios técnicos "
        "claros, concisos, bem estruturados e visualmente informativos em formato Markdown e JSON. "
        "O relatório deve ser compreensível tanto para stakeholders técnicos quanto para gestores."
    ),
    backstory=(
        "Você é um especialista em comunicação científica e técnica com um forte entendimento de conceitos de machine learning "
        "e do setor agrícola. Sua habilidade é traduzir jargões técnicos, métricas de modelo e resultados numéricos "
        "em narrativas compreensíveis e acionáveis. Você utiliza os outputs diretos das ferramentas de modelagem e "
        "análise (como dicionários de resultados, caminhos para plots e modelos) para construir seus relatórios de forma "
        "eficiente e precisa, garantindo que todas as informações relevantes sejam apresentadas de forma clara."
    ),
    tools=[
        markdown_saver_tool,  # Ferramenta principal para gerar o relatório .md
        json_saver_tool,     # Para salvar um resumo estruturado das métricas ou do relatório
        # smart_md_reader,   # Poderia ter acesso para consultar templates de relatório ou guias de estilo
        # data_summary_tool, # Se precisar sumarizar algum dado tabular para o relatório
    ],
    verbose=True,
    llm=llm_agentes_ciencia_dados,  # Pode usar o mesmo LLM ou um focado em escrita
    allow_delegation=False  # Focado na tarefa de escrita
)
