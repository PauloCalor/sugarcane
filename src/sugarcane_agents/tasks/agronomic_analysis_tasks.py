# src/tasks/agronomic_analysis_tasks.py
from crewai import Task, Agent
from textwrap import dedent
from typing import List, Optional, Dict, Any


class AgronomicAnalysisTasks:
    """
    Agrupa as definições de tarefas relacionadas a análises agronômicas especializadas.
    """

    def analisar_viabilidade_nova_variedade(self,
                                            agent: Agent,
                                            nome_nova_variedade: str,
                                            file_path_principal_talhoes: str,
                                            output_report_markdown_path: str
                                            ) -> Task:
        """
        Define uma Task para o agente Agrônomo realizar uma análise de viabilidade
        preliminar para a adoção de uma nova variedade de cana-de-açúcar.
        A task envolve pesquisa, análise comparativa e a geração de um parecer técnico.
        """
        description = dedent(f"""
            Sua missão é realizar uma análise de viabilidade preliminar completa sobre a potencial adoção
            da nova variedade de cana-de-açúcar: '{nome_nova_variedade}'.
            Você deve consolidar suas descobertas em um parecer técnico bem fundamentado em formato Markdown.

            **Passos Detalhados para sua Análise:**

            1.  **Pesquisa Externa Detalhada:**
                - Utilize sua ferramenta 'Perplexity Web Research Tool' para pesquisar exaustivamente as
                  características agronômicas e de mercado da variedade '{nome_nova_variedade}'.
                  Foque em: ciclo de maturação, potencial de produtividade (TCH), potencial de qualidade (ATR),
                  resistências a pragas e doenças, adaptabilidade a diferentes tipos de solo e clima,
                  e exigências de manejo (nutrição, irrigação, etc.).
                - Utilize sua ferramenta 'Smart MD Reader' para consultar o arquivo 'docs/anotacoes_operacionais.md'
                  e verificar se há menções a pragas, doenças ou condições de estresse relevantes em nossa usina
                  que possam impactar a nova variedade.
                - Cite as fontes de suas pesquisas sempre que possível.

            2.  **Análise Comparativa com Variedades Atuais:**
                a.  Primeiro, use sua 'Smart MD Reader Tool' para consultar o dicionário de dados em 'docs/book_dados.md'
                    para entender o significado das colunas relevantes no nosso dataset de talhões.
                b.  Em seguida, utilize sua 'Advanced CSV Data Tool' (operação 'get_summary' com 'include_value_counts_for_columns'
                    para a coluna de variedades) no dataset '{file_path_principal_talhoes}' para identificar
                    as 3 a 5 variedades atuais mais representativas por frequência.
                c.  Consulte o arquivo 'docs/anotacoes_operacionais.md' (usando 'Smart MD Reader Tool')
                    para buscar por comentários ou dados de desempenho sobre as variedades atuais.

            3.  **Elaboração de Tabela Comparativa:**
                Com base nas informações coletadas, estruture uma tabela em Markdown
                comparando a nova variedade '{nome_nova_variedade}' com as principais variedades atuais
                em critérios como TCH, ATR, resistência, ciclo, etc.

            4.  **Avaliação de Adequação aos Ambientes de Produção:**
                Analise (usando a 'Advanced CSV Data Tool') a distribuição das variedades atuais
                pelos diferentes ambientes de produção da usina (ex: coluna 'NM_AMBIENTE_PRODUCAO')
                e avalie se a '{nome_nova_variedade}' se adequaria bem a esses ambientes.

            5.  **Análise de Prós, Contras e Riscos Preliminares:**
                Sintetize sua análise em listas claras de prós, contras e riscos associados
                à adoção da nova variedade.

            6.  **Geração do Parecer Técnico:**
                Compile todos os pontos acima em um parecer técnico coeso e bem estruturado.
                Finalize com sua recomendação preliminar fundamentada (ex: "Recomenda-se iniciar testes em
                escala piloto", "Recomenda-se adoção gradual", "Não recomenda-se a adoção no momento por tais motivos").
                Utilize a 'Markdown Saver Tool' para salvar este parecer completo no caminho '{output_report_markdown_path}'.

            O output final desta tarefa DEVE SER o dicionário retornado pela 'Markdown Saver Tool'.
        """)

        expected_output = dedent(f"""
            Um dicionário Python estruturado, conforme retornado pela 'Markdown Saver Tool',
            confirmando o sucesso da operação de salvamento do parecer técnico.
            O dicionário DEVE incluir as seguintes chaves principais:
            - 'status': "sucesso" ou um tipo de erro (ex: "erro_io").
            - 'message': Mensagem descritiva (ex: "Sucesso: Conteúdo Markdown salvo com sucesso em...").
            - 'file_path': Caminho completo para o parecer técnico em Markdown salvo
              (deve ser '{output_report_markdown_path}').

            O conteúdo do arquivo Markdown salvo deve ser um parecer técnico detalhado
            sobre a viabilidade da variedade '{nome_nova_variedade}', cobrindo todos os
            pontos solicitados na descrição da tarefa e finalizando com uma recomendação clara.
        """)

        return Task(
            description=description,
            expected_output=expected_output,
            agent=agent,
            async_execution=False
        )

    def recomendar_praticas_de_manejo(self,  # Nome sugerido para o método
                                      agent: Agent,  # agronomo_perplexity_agent
                                      contexto_agronomico: str,  # Contexto detalhado do talhão/situação
                                      output_report_markdown_path: str  # Onde salvar o relatório
                                      ) -> Task:
        """
        Define uma Task para o agente Agrônomo Pesquisador fornecer recomendações de manejo
        integrado com base em um contexto agronômico específico, utilizando múltiplas
        fontes de informação (documentação interna, RAG e pesquisa web).
        """
        description = dedent(f"""
            Você é o Agrônomo Especialista em Cana-de-Açúcar e Pesquisador Científico.
            Sua missão é fornecer um conjunto de recomendações de melhores práticas de manejo integrado
            para a seguinte situação agronômica específica:
            
            **Contexto da Situação:**
            ---
            {contexto_agronomico}
            ---

            **Seu Processo de Análise e Recomendação:**

            1.  **Entendimento e Contextualização:**
                - Analise profundamente o contexto fornecido.
                - Utilize suas ferramentas para enriquecer sua compreensão.

            2.  **Consulta à Base de Conhecimento Interna:**
                - Use a 'Smart MD Reader Tool' para pesquisar em toda a pasta 'docs/' por documentos
                  relevantes (ex: 'anotacoes_operacionais.md', 'book_dados.md') que possam conter
                  informações sobre o manejo em condições similares às descritas no contexto.
                - Use a 'Agricultural RAG Consultation Tool' para fazer perguntas específicas à sua base
                  de conhecimento vetorial. Exemplo de pergunta para a RAG tool: "Quais as melhores
                  práticas de adubação para a variedade X em solos arenosos?".

            3.  **Pesquisa Externa e Científica:**
                - Utilize a 'Perplexity Web Research Tool' para buscar as informações científicas e
                  técnicas mais recentes e relevantes sobre o manejo nas condições especificadas.
                  Pesquise sobre: preparo do solo, nutrição, fitossanidade (pragas, doenças, plantas daninhas),
                  e práticas conservacionistas para o cenário descrito.

            4.  **Síntese e Geração do Relatório de Recomendações:**
                - Consolide todas as informações coletadas (internas e externas) em um relatório técnico
                  detalhado e bem estruturado em formato Markdown.
                - O relatório deve ser prático, acionável e fundamentado nas evidências que você coletou.
                - Utilize a 'Markdown Saver Tool' para salvar este relatório final no caminho: 
                  '{output_report_markdown_path}'.

            O output final desta tarefa deve ser o dicionário retornado pela 'Markdown Saver Tool'.
        """)

        expected_output = dedent(f"""
            Um dicionário Python estruturado, conforme retornado pela 'Markdown Saver Tool',
            confirmando o sucesso da operação de salvamento do relatório de recomendações.
            O dicionário DEVE incluir as seguintes chaves principais:
            - 'status': "sucesso" ou um tipo de erro.
            - 'message': Mensagem descritiva da operação.
            - 'file_path': Caminho completo para o relatório Markdown salvo
              (deve ser '{output_report_markdown_path}').

            O conteúdo do arquivo Markdown salvo deve ser um relatório técnico detalhado contendo:
            1. Análise do contexto agronômico fornecido.
            2. Recomendações de melhores práticas de manejo, divididas por categoria (ex: Preparo do Solo,
               Nutrição, Fitossanidade, etc.) e justificadas com base nas consultas realizadas.
            3. Identificação de potenciais desafios e pontos de atenção para o contexto específico.
            4. Fontes consultadas (links ou referências documentais).
        """)

        return Task(
            description=description,
            expected_output=expected_output,
            agent=agent,
            async_execution=False
            # O agente agronomo_perplexity_agent já deve ter as tools:
            # perplexity_web_search, smart_md_reader, rag_tool, markdown_saver_tool.
        )
