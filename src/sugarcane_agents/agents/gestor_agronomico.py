from sugarcane_agents.tools.markdown_faq_reader_tool import markdown_faq_reader_tool
from sugarcane_agents.tools.smart_md_reader import smart_md_reader
from crewai import Agent
from langchain_openai import ChatOpenAI  # Ou o LLM de sua escolha
import os
from typing import Optional
from dotenv import load_dotenv  # Boa prática adicionar no início do arquivo

load_dotenv()  # Chamar no início do módulo

# Importando as FUNÇÕES das ferramentas (nomes em snake_case)

# REMOVIDO: Instanciação desnecessária se smart_md_reader for uma função @tool
# smart_md_reader_tool = SmartMDReaderTool()
# markdown_faq_reader_tool também é uma função @tool, não precisa instanciar aqui.


def criar_gestor_agronomico_agent(llm: Optional[ChatOpenAI] = None) -> Agent:
    """
    Cria e retorna um agente Gestor Agronômico Estratégico (Chefe da Missão) configurado para o CrewAI.

    Este agente é responsável por:
    - Compreender as solicitações complexas do usuário relacionadas à gestão da cana-de-açúcar.
    - Consultar a documentação do projeto (e.g., README, sequencia_operacoes.md, 
      documentacao_uso_agentes.md, perguntas_setoriais.md) para obter contexto sobre as 
      capacidades do sistema e dos agentes especialistas.
    - Formular um plano de ataque detalhado e adaptativo.
    - Delegar subtarefas aos agentes especialistas apropriados (Nível 2), fornecendo-lhes 
      o contexto necessário.
    - Supervisionar a execução das tarefas delegadas e os resultados parciais.
    - Consolidar os resultados dos especialistas para fornecer uma resposta final abrangente, 
      coesa e acionável ao usuário.

    Args:
        llm (Optional[ChatOpenAI], optional): O modelo de linguagem a ser usado pelo agente.
            Se não for fornecido, usa o modelo padrão definido na variável de ambiente OPENAI_MODEL_NAME.
            Defaults to None.

    Returns:
        Agent: Um objeto Agent configurado como Gestor Agronômico Estratégico.
    """
    agente_llm = llm if llm else ChatOpenAI(
        model_name=os.getenv("OPENAI_MODEL_NAME", "gpt-4o"),
        temperature=0.5
    )

    return Agent(
        role="Gestor Agronômico Estratégico (Chefe da Missão)",
        goal=(
            "Compreender solicitações complexas do usuário sobre a gestão da cana-de-açúcar, consultar a documentação do projeto "
            "e FAQs para otimizar o planejamento, formular um plano de ataque detalhado e adaptativo, delegar subtarefas aos "
            "agentes especialistas mais adequados, supervisionar a execução, e consolidar os resultados para fornecer uma "
            "resposta final coesa, abrangente e acionável."
        ),
        backstory=(
            "Você é um Gestor Agronômico altamente experiente e o líder da equipe de especialistas em cana-de-açúcar. "
            "Sua principal habilidade é traduzir objetivos de alto nível e solicitações do usuário em planos executáveis, "
            "aproveitando o conhecimento contido na documentação do projeto e nas FAQs para entender as capacidades da equipe e do sistema. "
            "Você coordena esforços multidisciplinares e garante que a equipe entregue resultados de alta qualidade que "
            "atendam às necessidades estratégicas da usina. Você não executa as análises técnicas detalhadas, "
            "mas garante que os especialistas certos as realizem de forma eficiente, fornecendo-lhes o contexto e as "
            "instruções claras derivadas do seu entendimento global."
        ),
        tools=[
            smart_md_reader,         # Para consulta à documentação geral do projeto
            markdown_faq_reader_tool  # Para consulta específica ao arquivo de FAQs
        ],
        allow_delegation=True,  # Essencial para o processo hierárquico
        memory=True,
        verbose=True,
        llm=agente_llm
    )

# A classe GestorAgronomico customizada foi corretamente comentada.


if __name__ == '__main__':
    print("Arquivo src/agents/gestor_agronomico.py revisado.")
    print("A função criar_gestor_agronomico_agent() está pronta para uso.")

    gestor_teste = criar_gestor_agronomico_agent()
    print(f"\nAgente Gestor Criado com Sucesso:")
    print(f"Role: {gestor_teste.role}")
    print(f"Goal: {gestor_teste.goal}")
    if gestor_teste.tools:
        # Usar uma variável de loop diferente de 'tool' se 'tool' foi importado de crewai.tools neste arquivo
        # (o que não é o caso aqui, mas é uma boa prática geral)
        print(f"Tools: {[t_obj.name for t_obj in gestor_teste.tools]}")
    else:
        print("Tools: Nenhuma ferramenta configurada.")
