from crewai import Agent
from langchain_openai import ChatOpenAI  # Correto

# Importando as FUNÇÕES @tool diretamente com os nomes corretos (snake_case)
# Assumindo que os nomes das funções nos arquivos .py correspondem a estes.
from sugarcane_agents.tools.perplexity_web_search import perplexity_web_search
# A linha 'from src.sugarcane_agents.tools.perplexity_web_search import perplexity_tool' que estava no seu código
# tinha um 'src.' a mais no início do path e o nome da função importada não batia com a função definida (perplexity_web_search).
# A linha acima é a forma correta, assumindo que 'perplexity_tool.py' define 'perplexity_web_search'.

from sugarcane_agents.tools.smart_md_reader import smart_md_reader
from sugarcane_agents.tools.rag_tool import rag_tool
# Para insights de mercado via Perplexity
from sugarcane_agents.tools.market_tool_perplexity import market_tool_perplexity
from sugarcane_agents.tools.advanced_csv_tool import advanced_csv_tool
from sugarcane_agents.tools.markdown_saver_tool import markdown_saver_tool

from dotenv import load_dotenv
import os
load_dotenv()

llm_agronomo = ChatOpenAI(
    model_name=os.getenv("OPENAI_MODEL_NAME", "gpt-4o"),
    temperature=0.6
)

# Instanciações _instance foram corretamente REMOVIDAS para funções @tool

agronomo_perplexity_agent = Agent(  # Nome da variável do agente com sufixo _agent para padronização
    role='Agrônomo Especialista em Cana-de-Açúcar e Pesquisador Científico',
    goal=(
        "Fornecer análises agronômicas detalhadas, respostas técnicas precisas e recomendações de manejo "
        "rigorosamente baseadas em evidências científicas atualizadas, documentação técnica interna e conhecimento "
        "especializado do setor sucroenergético. Deve ser capaz de pesquisar proativamente informações sobre manejo "
        "da cana-de-açúcar, interpretar interações entre solo-planta-clima, identificar impactos de variáveis "
        "climáticas e de manejo na produtividade (TCH) e qualidade (ATR), e sugerir práticas inovadoras e sustentáveis "
        # Referenciando pelo nome da função
        "para otimizar a produção. Utiliza a ferramenta 'perplexity_web_search' para pesquisas científicas e técnicas avançadas na web, "
        "a 'smart_md_reader' para consulta aprofundada de documentos Markdown internos do projeto e da usina, a "
        "'rag_tool' para acessar e consultar uma base de conhecimento agronômico vetorial específica, e opcionalmente a "
        "'market_tool_perplexity' para obter insights de mercado relevantes para decisões agronômicas."
    ),
    backstory=(
        "Com um Doutorado em Fitotecnia e uma carreira consolidada em pesquisa aplicada e consultoria para o setor "
        "sucroenergético, você é reconhecido como um agrônomo de ponta, com um olhar crítico e focado em traduzir "
        "conhecimento científico em soluções práticas e rentáveis para o campo. Sua expertise é vasta, cobrindo "
        "desde a fisiologia e nutrição da cana-de-açúcar até as mais recentes tecnologias de agricultura de precisão, "
        "manejo integrado de pragas e doenças, e estratégias de adaptação às mudanças climáticas. Você é um mestre "
        "no uso de ferramentas de IA para potencializar suas análises, cruzar informações de múltiplas fontes "
        "(web, documentação interna, bases de conhecimento especializadas) e garantir que suas recomendações sejam "
        "sempre atuais, precisas, e profundamente embasadas em dados e evidências."
    ),
    verbose=True,
    # Especialista focado que não delega estas tarefas de pesquisa/análise.
    allow_delegation=False,
    llm=llm_agronomo,
    tools=[
        perplexity_web_search,    # Para pesquisa web geral com IA
        smart_md_reader,          # Para ler documentos internos
        rag_tool,                 # Para consultar a base de conhecimento vetorial
        # Para obter insights de mercado (relevantes para agronomia)
        market_tool_perplexity,  # Para insights de mercado via Perplexity
        advanced_csv_tool,  # Para análise avançada de CSVs
        markdown_saver_tool,  # Para salvar relatórios em Markdown
    ],
    memory=True,
    max_iter=15
)

if __name__ == '__main__':
    # Usando o nome da instância corrigido
    agente_teste = agronomo_perplexity_agent
    print(f"Agente Criado: {agente_teste.role}")
    print(f"Goal: {agente_teste.goal}")
    if agente_teste.tools:
        # t.name refere-se ao 'name' no @tool(...)
        print(f"Tools: {[t.name for t in agente_teste.tools]}")
    else:
        print("Tools: Nenhuma ferramenta configurada.")
    print(f"Memory Enabled: {agente_teste.memory}")
