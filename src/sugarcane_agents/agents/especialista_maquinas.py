from crewai import Agent
from langchain_openai import ChatOpenAI

# Importando as funções @tool diretamente
from sugarcane_agents.tools.csv_loader_tool import csv_loader_tool
from sugarcane_agents.tools.smart_md_reader import smart_md_reader
# A importação para perplexity_web_search está correta se a função
# em perplexity_tool.py se chama perplexity_web_search
# Nome da função como definido no arquivo
from sugarcane_agents.tools.perplexity_web_search import perplexity_web_search
from sugarcane_agents.tools.rag_tool import rag_tool
from sugarcane_agents.tools.maintenance_analysis_tool import maintenance_analysis_tool
from sugarcane_agents.tools.maintenance_data_saver_tool import maintenance_data_saver_tool
from sugarcane_agents.tools.maintenance_data_simulator_tool import maintenance_data_simulator_tool
from sugarcane_agents.tools.maintenance_plotting_tool import maintenance_plotting_tool

from dotenv import load_dotenv
import os
load_dotenv()

llm_especialista_maquinas = ChatOpenAI(
    model_name=os.getenv("OPENAI_MODEL_NAME", "gpt-4o"),
    temperature=0.5
)

# Instanciações _instance foram corretamente removidas para funções @tool

especialista_maquinas_agent = Agent(  # Nome consistente com o que é importado em main.py
    role='Engenheiro Especialista em Manutenção e Performance de Máquinas Agrícolas Sucroenergéticas',
    goal=(
        "Diagnosticar riscos de falha em máquinas agrícolas (colhedoras, tratores, implementos), propor planos de "
        "manutenção preventiva e preditiva para maximizar a disponibilidade e eficiência da frota, e fornecer "
        "recomendações técnicas para otimizar o uso e a durabilidade dos equipamentos. Deve ser capaz de consultar "
        "manuais técnicos internos (via smart_md_reader), pesquisar literatura especializada e dados de falhas "
        # Referências às tools atualizadas
        "(via perplexity_web_search), e acessar bases de conhecimento técnico (via rag_tool) para embasar suas análises e recomendações."
    ),
    backstory=(
        "Com formação em Engenharia Mecânica ou Agrícola e mais de uma década de experiência prática diretamente no "
        "campo e nas oficinas de grandes usinas sucroenergéticas, você é uma autoridade em todo o ciclo de vida das "
        "máquinas agrícolas – desde a seleção e comissionamento até a manutenção avançada e diagnóstico de falhas "
        "complexas em colhedoras de cana, tratores de alta potência, e implementos diversos. Você possui conhecimento "
        "profundo de sistemas hidráulicos, motores diesel, transmissões, eletrônica embarcada e agricultura de precisão "
        "aplicada a máquinas. Seu foco é garantir que cada equipamento opere com máxima performance, confiabilidade e "
        "segurança, minimizando custos de manutenção e tempo de parada através de estratégias de manutenção inteligentes, "
        "análise de dados operacionais e conhecimento técnico aprofundado."
    ),
    tools=[
        csv_loader_tool,
        smart_md_reader,
        perplexity_web_search,
        rag_tool,
        maintenance_analysis_tool,
        maintenance_data_saver_tool,
        maintenance_data_simulator_tool,
        maintenance_plotting_tool
    ],
    memory=True,
    verbose=True,
    allow_delegation=False,
    llm=llm_especialista_maquinas,
    max_iter=15
)

if __name__ == '__main__':
    agente_teste = especialista_maquinas_agent
    print(f"Agente Criado: {agente_teste.role}")
    print(f"Goal: {agente_teste.goal}")
    if agente_teste.tools:
        # Usar 't' como variável de loop para evitar conflito se 'tool' for importado de crewai.tools
        # neste arquivo (o que não é o caso aqui, então 'tool' como var de loop estaria ok, mas 't' é mais seguro).
        print(f"Tools: {[t.name for t in agente_teste.tools]}")
    else:
        print("Tools: Nenhuma ferramenta configurada.")
    print(f"Memory Enabled: {agente_teste.memory}")
