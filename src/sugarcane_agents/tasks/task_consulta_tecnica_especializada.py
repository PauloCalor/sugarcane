from crewai import Task, Agent  # Agent importado para type hinting
from textwrap import dedent
from typing import List, Optional, Dict, Any  # Tipagem completa e correta

# A importação 'from crewai.tools import tool' não é necessária aqui, pois esta
# classe define uma Task, e não cria uma Tool. Apenas o tipo List[Any] ou List[callable]
# seria usado para o parâmetro de tools, se necessário.


class TechnicalQueryTasks:
    """
    Agrupa as definições de tarefas relacionadas a consultas técnicas especializadas
    que são orquestradas por um agente gerente em um processo hierárquico.
    """

    def responder_pergunta_tecnica(self,
                                   # Agente gerente (ex: gestor_agronomico_agent)
                                   agent: Agent,
                                   pergunta: str,
                                   categoria: str,
                                   contexto_adicional: Optional[str] = None
                                   # O parâmetro 'tools' é menos comum aqui, pois o manager delega para agentes
                                   # que já possuem suas próprias ferramentas. O manager usa suas próprias tools de
                                   # planejamento, se houver.
                                   # tools: Optional[List[Any]] = None
                                   ) -> Task:
        """
        Cria uma Task de alto nível para um agente gerente. A tarefa instrui o gerente
        a entender uma pergunta técnica, planejar uma solução e delegar subtarefas
        aos especialistas corretos para formular uma resposta completa.
        """
        # A descrição é o prompt principal para o agente gerente.
        # Ela precisa ser clara sobre seu papel de orquestrador.
        description = dedent(f"""
            Você é o Gestor Estratégico (Chefe da Missão). Sua principal responsabilidade é
            orquestrar uma resposta completa e precisa para a seguinte pergunta técnica:

            **Pergunta do Usuário:** "{pergunta}"
            
            **Categoria da Pergunta:** "{categoria}"

            **Seu Processo de Trabalho:**
            1.  **Entenda a Pergunta:** Analise profundamente a pergunta e o contexto adicional (se houver)
                para entender completamente a necessidade do usuário.
            2.  **Consulte sua Base de Conhecimento:** Use suas ferramentas (como a 'Smart MD Reader Tool' ou a
                'Markdown FAQ Reader Tool') para consultar a documentação do projeto, guias de operação
                ou FAQs. Isso o ajudará a entender quais agentes especialistas e ferramentas
                são mais adequados para cada parte da pergunta.
            3.  **Formule um Plano de Ação:** Com base na sua análise, crie um plano passo a passo para
                responder à pergunta. Este plano deve envolver a delegação de subtarefas claras e
                específicas para os agentes especialistas disponíveis na sua equipe.
            4.  **Delegue as Subtarefas:** Para cada passo do seu plano, delegue uma subtarefa para o
                agente especialista mais qualificado (ex: Engenheiro de Dados para dados, Analista de Dados
                para EDA, Especialista em Máquinas para manutenção, Agrônomo para práticas de cultivo,
                Agente Econômico para análises financeiras, Cientista de Dados para modelagem).
                Forneça a eles todo o contexto necessário.
            5.  **Sintetize os Resultados:** Colete e analise as respostas e os resultados fornecidos
                pelos seus especialistas.
            6.  **Formule a Resposta Final:** Consolide todas as informações em uma resposta final,
                coesa, abrangente e acionável para o usuário.

            **Contexto Adicional Fornecido (se houver):**
            "{contexto_adicional if contexto_adicional else "Nenhum contexto adicional foi fornecido."}"
            
            Comece agora executando seu plano.
        """)

        # O expected_output para uma task de um agente gerente deve focar na qualidade da resposta final consolidada.
        expected_output = dedent(f"""
            Uma resposta final completa, precisa e bem fundamentada para a pergunta original: '{pergunta}'.
            A resposta deve ser formatada em Markdown para clareza e deve integrar de forma coesa
            as contribuições dos diferentes agentes especialistas que foram consultados.
            Se a pergunta não puder ser respondida completamente, a resposta final deve explicar
            claramente as limitações encontradas e sugerir próximos passos ou informações necessárias.
        """)

        # A task é atribuída ao agente gerente. O processo hierárquico do CrewAI
        # garantirá que ele possa delegar para os outros agentes na mesma Crew.
        return Task(
            description=description,
            agent=agent,
            expected_output=expected_output,
            async_execution=False
            # Não é necessário passar as tools aqui, pois o manager e os especialistas já as possuem.
            # O manager usará suas próprias tools e os especialistas usarão as deles quando receberem uma tarefa delegada.
        )
