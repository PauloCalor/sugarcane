from crewai import Task, Agent  # Agent importado para type hinting
from textwrap import dedent
from typing import Optional, List, Dict, Any  # Tipagem completa
from pathlib import Path

# Não há necessidade de importar as tools aqui.
# As descrições das tasks devem referenciar os NOMES das tools que o agente designado já possui.


class MaintenanceAnalysisTasks:

    def simular_dados_de_manutencao(self,
                                    agent: Agent,  # Agente com MaintenanceDataSimulatorTool
                                    num_maquinas: int,
                                    num_dias_historico: int
                                    ) -> Task:
        """
        Define uma Task para o agente simular dados de manutenção de máquinas agrícolas.
        O agente deve usar sua 'Agricultural Machinery Maintenance Data Simulator' Tool.
        """
        return Task(
            description=dedent(f"""
                Sua tarefa é gerar um conjunto de dados sintético de manutenção de máquinas agrícolas.
                Utilize a ferramenta 'Agricultural Machinery Maintenance Data Simulator'.
                Configure a simulação com os seguintes parâmetros:
                - num_maquinas: {num_maquinas}
                - num_dias_historico: {num_dias_historico}
                
                O output desta tarefa DEVE SER o dicionário Python completo retornado pela ferramenta,
                contendo o status da simulação e os dados simulados (chave 'simulated_data').
            """),
            expected_output=dedent(f"""
                Um dicionário Python detalhado, conforme retornado pela ferramenta de simulação.
                Este dicionário DEVE incluir:
                - 'status': "sucesso" ou um tipo de erro (ex: "erro_parametro", "erro_simulacao").
                - 'message': Mensagem descritiva.
                - 'simulated_data' (OBRIGATÓRIO se status="sucesso"): Uma lista de dicionários, onde cada
                  dicionário representa um registro de manutenção simulado.
                - 'num_maquinas_simuladas' (se sucesso): {num_maquinas}.
                - 'periodo_historico_dias' (se sucesso): {num_dias_historico}.

                Exemplo de output de sucesso:
                {{
                    "status": "sucesso",
                    "message": "Simulação de dados de manutenção concluída. X registros gerados.",
                    "simulated_data": [{{'id_maquina': 'MAQ001', 'custo_manutencao_brl': 500.75, ...}}, ...],
                    "num_maquinas_simuladas": {num_maquinas},
                    "periodo_historico_dias": {num_dias_historico}
                }}
            """),
            agent=agent
        )

    def analisar_dados_de_manutencao(self,
                                     agent: Agent,  # Agente com MaintenanceAnalysisTool
                                     # Task que gerou/forneceu os dados
                                     context_tasks: Optional[List[Task]] = None,
                                     # Parâmetro explícito para o path se os dados não vêm do contexto da simulação
                                     input_data_path_if_not_simulated: Optional[str] = None,
                                     top_n_maquinas: int = 5  # Parâmetro para a tool
                                     ) -> Task:
        """
        Define uma Task para o agente realizar uma análise estatística completa dos dados de manutenção.
        O agente deve usar sua 'Maintenance Data Analysis Tool'.
        """
        # Constrói a parte da descrição que lida com a origem dos dados
        data_source_instruction = ""
        # Se houver contexto da task de simulação
        if context_tasks and context_tasks[0]:
            data_source_instruction = f"""
                Os dados de manutenção a serem analisados foram gerados pela tarefa anterior
                (output da task '{context_tasks[0].description[:50].strip().replace(chr(10), ' ')}...').
                Este output é um dicionário. Você DEVE extrair a lista de dicionários de dados da chave 
                'simulated_data' deste resultado para usar como input 'data_manutencao' para a sua ferramenta de análise.
            """
        elif input_data_path_if_not_simulated:
            data_source_instruction = f"""
                Os dados de manutenção a serem analisados devem ser carregados do arquivo CSV localizado em 
                '{input_data_path_if_not_simulated}'. Sua ferramenta 'Maintenance Data Analysis Tool'
                precisa receber os dados como uma lista de dicionários. Portanto, se a 'Maintenance Data Analysis Tool'
                não carregar CSVs diretamente, você deve PRIMEIRO usar sua 'CSV Loader Tool' para carregar 
                o arquivo '{input_data_path_if_not_simulated}' (use sep=';', encoding='latin1') e então passar os dados 
                carregados (da chave 'data_sample' ou uma chave de dados completos do output do loader) 
                para a 'Maintenance Data Analysis Tool'.
            """
        else:  # Erro de lógica no Flow se nem contexto nem path forem fornecidos adequadamente
            data_source_instruction = "ERRO DE CONFIGURAÇÃO DO FLOW: Fonte de dados não especificada."

        return Task(
            description=dedent(f"""
                Sua responsabilidade é realizar uma análise estatística detalhada e abrangente
                sobre os dados de manutenção de máquinas agrícolas.
                {data_source_instruction}
                
                Utilize a ferramenta 'Maintenance Data Analysis Tool'. Configure-a para analisar
                as top {top_n_maquinas} máquinas mais problemáticas.
                A análise deve cobrir, no mínimo:
                - Estatísticas gerais de manutenção.
                - Análise agregada por tipo de manutenção (custos, tempo de inatividade).
                - Análise agregada por tipo de máquina.
                - Análise agregada por componente afetado (frequência, custos).
                - Análise temporal mensal de custos e quantidade de eventos.
                - Identificação das {top_n_maquinas} máquinas mais problemáticas por custo total e por frequência de eventos.
                
                O output desta tarefa DEVE SER o dicionário Python completo retornado pela 
                'Maintenance Data Analysis Tool', contendo todas as seções da análise.
            """),
            agent=agent,
            context=context_tasks if context_tasks else [],
            expected_output=dedent("""
                Um dicionário Python detalhado, conforme retornado pela 'Maintenance Data Analysis Tool'.
                Este dicionário DEVE incluir uma chave 'status' ("sucesso" ou tipo de erro) e 'message'.
                Se sucesso, deve incluir uma chave principal 'analises' contendo sub-dicionários para:
                - 'estatisticas_gerais'
                - 'analise_por_tipo_manutencao' (lista de dicts)
                - 'analise_por_tipo_maquina' (lista de dicts)
                - 'analise_por_componente_afetado' (lista de dicts)
                - 'analise_temporal_mensal' (lista de dicts)
                - 'top_maquinas_por_custo' (lista de dicts)
                - 'top_maquinas_por_frequencia' (lista de dicts)
                
                Exemplo (sucesso, estrutura parcial):
                {{
                    "status": "sucesso",
                    "message": "Análise de dados de manutenção concluída.",
                    "analises": {{
                        "estatisticas_gerais": {{"total_registros_manutencao": 100, ...}},
                        "analise_por_tipo_manutencao": [{{"tipo_manutencao": "Corretiva", "custo_total_brl": 50000, ...}}],
                        ...
                    }}
                }}
            """)
        )

    def gerar_visualizacoes_de_manutencao(self,
                                          agent: Agent,  # Agente com MaintenancePlottingTool
                                          output_dir_plots: str,
                                          # Deve conter task_simulacao/dados e task_analise
                                          context_tasks: List[Task],
                                          # Parâmetro para o path dos dados se não vierem da simulação
                                          input_data_path_if_not_simulated: Optional[str] = None
                                          ) -> Task:
        """
        Define uma Task para gerar visualizações dos dados e análises de manutenção.
        O agente deve usar sua 'Maintenance Data Plotting Tool'.
        """
        # Determina a origem dos dados de preço para a descrição da task
        data_source_desc_for_plot = ""
        if any(task.description.startswith("Sua tarefa é gerar um conjunto de dados sintético") for task in context_tasks):
            data_source_desc_for_plot = "Use os dados de manutenção simulados (provavelmente da chave 'simulated_data' do output da primeira task no contexto) como 'df_manutencao_data'."
        elif input_data_path_if_not_simulated:
            data_source_desc_for_plot = f"Carregue os dados de manutenção do arquivo '{input_data_path_if_not_simulated}' (use 'CSV Loader Tool' se a 'Maintenance Plotting Tool' não carregar CSVs) e use-os como 'df_manutencao_data'."
        else:
            data_source_desc_for_plot = "ERRO DE CONFIGURAÇÃO: Fonte de dados para plots não especificada."

        return Task(
            description=dedent(f"""
                Sua missão é gerar um conjunto de visualizações gráficas para ilustrar os dados e as análises de manutenção.
                {data_source_desc_for_plot}
                Os resultados da análise estatística detalhada (que incluem agregações como 'analise_temporal_mensal')
                estão disponíveis no output da tarefa de análise de dados anterior (a segunda task no contexto, chave 'analises').
                Passe esses resultados como o argumento 'resultados_analise' para a ferramenta de plotagem.
                
                Utilize a ferramenta 'Maintenance Data Plotting Tool'.
                Configure a ferramenta para salvar todos os plots no diretório: '{output_dir_plots}'.
                Os plots a serem gerados devem incluir, no mínimo:
                - Distribuição de custos por tipo de manutenção (Boxplot).
                - Tempo médio de inatividade por tipo de máquina (Barplot).
                - Top N componentes por frequência de manutenção (Barplot).
                - Evolução mensal dos custos totais de manutenção (Lineplot, usando os dados de 'analise_temporal_mensal').
                - Relação entre horas de uso desde a última manutenção e custo (Scatterplot).
                
                O output desta tarefa deve ser o dicionário completo retornado pela 'Maintenance Data Plotting Tool'.
            """),
            agent=agent,
            # Passa [task_dados_manutencao, task_analise_dados]
            context=context_tasks,
            expected_output=dedent(f"""
                Um dicionário Python detalhado, conforme retornado pela 'Maintenance Data Plotting Tool'.
                Este dicionário DEVE incluir:
                - 'status': "sucesso" ou tipo de erro/aviso.
                - 'message': Mensagem descritiva.
                - 'plots_gerados_info' (se status="sucesso" ou "aviso_..."): Uma lista de dicionários, onde cada 
                  dicionário contém 'tipo_plot', 'descricao_plot', e 'caminho_arquivo_plot' para cada plot gerado.
                
                Exemplo (sucesso):
                {{
                    "status": "sucesso",
                    "message": "Geração de visualizações concluída...",
                    "plots_gerados_info": [
                        {{"tipo_plot": "boxplot", "descricao": "Distribuição de Custos...", "caminho_arquivo": "{output_dir_plots}/custos_por_tipo.png"}},
                        ...
                    ]
                }}
            """)
        )

    def consultar_especialista_para_recomendacoes(self,
                                                  agent: Agent,  # machine_expert_agent
                                                  # [task_analisar_dados, task_visualizacoes]
                                                  context_tasks: List[Task]
                                                  ) -> Task:
        """
        Define uma Task para o especialista em máquinas fornecer recomendações.
        """
        return Task(
            description=dedent(f"""
                Você é o Engenheiro Especialista em Manutenção e Performance de Máquinas Agrícolas.
                Com base nos resultados da análise de dados de manutenção (primeiro item no contexto, chave 'analises')
                e nas informações sobre as visualizações geradas (segundo item no contexto, chave 'plots_gerados_info',
                que lista os caminhos dos arquivos de plots), sua tarefa é fornecer um relatório textual detalhado 
                com recomendações acionáveis.

                Seu relatório deve abordar os seguintes pontos, utilizando seu conhecimento especializado e,
                se necessário, suas ferramentas de pesquisa (Perplexity, RAG, SmartMDReader) para enriquecer suas conclusões:
                1.  Estratégias para otimizar o programa de manutenção preventiva existente.
                2.  Táticas para reduzir os custos gerais de manutenção identificados na análise.
                3.  Planos para minimizar o tempo de inatividade das máquinas, com base nos dados e plots.
                4.  Identificação e discussão sobre componentes ou tipos de máquinas que são críticos 
                    e necessitam de atenção especial (ex: investigação para manutenção preditiva,
                    sugestão de substituição de componentes problemáticos, etc.).
                5.  Sugestões para melhorar a coleta de dados de manutenção para permitir análises
                    futuras ainda mais precisas e insights mais profundos.
                
                Seu output deve ser um texto bem estruturado em formato Markdown.
            """),
            agent=agent,
            context=context_tasks,
            expected_output=dedent("""
                Um relatório textual abrangente e bem fundamentado em formato Markdown.
                Este relatório deve conter suas análises especializadas e recomendações práticas
                cobrindo todos os 5 pontos solicitados na descrição da tarefa.
                A resposta deve ser apenas o conteúdo Markdown do relatório.
            """)
        )

    def compilar_relatorio_final_manutencao(self,
                                            agent: Agent,  # report_compiler_agent
                                            # [task_dados, task_analise, task_visualizacoes, task_recomendacoes]
                                            context_tasks: List[Task],
                                            output_dir_report_base: str,  # Diretório base para salvar os artefatos finais
                                            # Parâmetros para as tools de salvamento
                                            output_csv_data_filename: str = "dados_manutencao_finais.csv",
                                            output_json_analysis_filename: str = "analise_manutencao_detalhada.json",
                                            output_md_report_filename: str = "relatorio_consolidado_manutencao.md"
                                            ) -> Task:
        """
        Define uma Task para compilar e salvar o relatório final e os artefatos da análise de manutenção.
        O agente deve usar 'MaintenanceDataSaverTool' e 'MarkdownSaverTool'.
        """
        # Constrói os caminhos completos para os arquivos de saída
        final_csv_path = str(Path(output_dir_report_base) /
                             "dados" / output_csv_data_filename)
        final_json_path = str(Path(output_dir_report_base) /
                              "dados" / output_json_analysis_filename)
        final_md_path = str(Path(output_dir_report_base) /
                            output_md_report_filename)

        return Task(
            description=dedent(f"""
                Sua tarefa final é consolidar todos os resultados e artefatos do fluxo de análise de manutenção
                e gerar um relatório final abrangente.
                
                Você receberá no contexto os outputs das seguintes tarefas anteriores:
                1.  Dados de Manutenção (da task de simulação/carregamento - output é um dict com 'simulated_data' ou referência ao path).
                2.  Resultados da Análise de Dados (da task de análise - output é um dict com 'analises').
                3.  Informações sobre Visualizações Geradas (da task de plots - output é um dict com 'plots_gerados_info').
                4.  Recomendações do Especialista (da task de consulta - output é um texto Markdown).

                **Ações a Serem Realizadas:**

                A. **Salvar Artefatos de Dados e Análise (usando 'Maintenance Data Saver Tool'):**
                   - Extraia os dados de manutenção (DataFrame ou List[Dict]) do output da primeira task no contexto (chave 'simulated_data' ou carregue do path se fornecido no contexto).
                   - Extraia o dicionário completo de resultados da análise (chave 'analises') do output da segunda task no contexto.
                   - Use a 'Maintenance Data Saver Tool' com os seguintes parâmetros:
                     - df_manutencao_data: (os dados de manutenção extraídos)
                     - resultados_analise: (o dicionário de análise extraído)
                     - output_dir: '{Path(final_csv_path).parent}' (para o CSV) e '{Path(final_json_path).parent}' (para o JSON)
                       (Nota: a tool internamente pode criar subpastas 'csv' e 'json', então o path para a tool seria '{output_dir_report_base}/dados')
                     - df_filename_prefix: (extraia do nome do arquivo '{output_csv_data_filename}')
                     - analysis_filename_prefix: (extraia do nome do arquivo '{output_json_analysis_filename}')
                   O output desta etapa da tool será um dicionário com os caminhos dos arquivos salvos.

                B. **Construir e Salvar Relatório Final em Markdown (usando 'Markdown Saver Tool'):**
                   - Crie um relatório Markdown abrangente em '{final_md_path}'.
                   - Este relatório deve ser bem estruturado e incluir:
                     1. Título: "Relatório Consolidado de Análise de Manutenção de Máquinas Agrícolas" e Data.
                     2. Introdução: Breve descrição da análise realizada.
                     3. Fonte dos Dados: Indicar se foram usados dados simulados ou de arquivo (se esta informação estiver no contexto).
                     4. Resumo das Estatísticas Gerais da Manutenção (baseado nos resultados da análise).
                     5. Principais Descobertas: Sumarizar os achados da análise por tipo de manutenção, tipo de máquina, e componente. Destaque as máquinas mais problemáticas.
                     6. Visualizações Chave: Incorpore (como links relativos ou descrições) os plots mais importantes gerados. Os caminhos dos plots estão no output da task de visualização (chave 'plots_gerados_info'). Assuma que os plots estão em um subdiretório 'visualizacoes_manutencao' relativo a este relatório.
                     7. Recomendações do Especialista: Inclua o texto completo das recomendações fornecidas pela task do especialista.
                     8. Conclusão: Breve resumo dos achados e próximos passos sugeridos.
                   - Utilize a 'Markdown Saver Tool' para salvar este conteúdo Markdown.

                O output final desta tarefa deve ser um dicionário consolidando os caminhos de todos os artefatos salvos.
            """),
            agent=agent,
            context=context_tasks,
            expected_output=dedent(f"""
                Um dicionário Python confirmando a criação e o salvamento de todos os artefatos finais.
                O dicionário DEVE incluir as seguintes chaves:
                - 'status': "sucesso" ou tipo de erro.
                - 'message': Mensagem descritiva.
                - 'path_relatorio_markdown_final': Caminho completo para o relatório MD consolidado (deve ser '{final_md_path}').
                - 'path_dados_csv_finais': Caminho para o arquivo CSV com os dados de manutenção usados/processados 
                  (salvo pela MaintenanceDataSaverTool, ex: '{final_csv_path}').
                - 'path_analise_json_finais': Caminho para o arquivo JSON com os resultados detalhados da análise
                  (salvo pela MaintenanceDataSaverTool, ex: '{final_json_path}').
                - 'lista_caminhos_plots_referenciados' (opcional): Uma lista dos caminhos dos plots que foram 
                  incluídos ou referenciados no relatório Markdown.
                
                Exemplo (sucesso):
                {{
                    "status": "sucesso",
                    "message": "Relatório final de manutenção e todos os artefatos de dados e análises foram salvos com sucesso.",
                    "path_relatorio_markdown_final": "{final_md_path}",
                    "path_dados_csv_finais": "{final_csv_path}",
                    "path_analise_json_finais": "{final_json_path}"
                }}
            """)
        )

    def gerar_plano_manutencao_preditiva(self,  # Nome do método
                                         agent: Agent,  # especialista_maquinas_agent
                                         nome_maquina: str,
                                         tempo_uso_horas: int,
                                         periodo_projecao_falha_dias: int,
                                         # Este path é opcional
                                         file_path_historico_maquinas: Optional[str] = None
                                         ) -> Task:
        """
        Define uma Task para o especialista em máquinas analisar o risco de falha
        de um equipamento específico e propor um plano de manutenção preditiva/preventiva.
        """

        # Instruções dinâmicas sobre a análise de dados históricos
        instrucao_analise_historico = ""
        if file_path_historico_maquinas:
            instrucao_analise_historico = dedent(f"""
            3.  **Análise de Dados Históricos (Opcional):**
                Um arquivo com dados históricos de manutenção foi fornecido em '{file_path_historico_maquinas}'.
                Utilize sua 'CSV Loader Tool' para carregar este arquivo. Em seguida, analise o histórico
                de falhas e manutenções anteriores desta máquina ou de modelos similares.
                Foque em identificar padrões de falha, frequência de manutenção de componentes e custos.
            """)
        else:
            instrucao_analise_historico = dedent("""
            3.  **Análise de Dados Históricos (Opcional):**
                Nenhum arquivo de dados históricos foi fornecido. Sua análise deve se basear
                exclusivamente em manuais técnicos e pesquisa externa. Mencione esta limitação no seu relatório.
            """)

        description = dedent(f"""
            Sua missão é atuar como Engenheiro Especialista para analisar o risco de falha e
            propor um plano de manutenção detalhado para a máquina: '{nome_maquina}',
            que atualmente possui {tempo_uso_horas} horas de uso. A análise deve cobrir os
            próximos {periodo_projecao_falha_dias} dias.

            **Processo de Análise Obrigatório:**

            1.  **Consulta a Manuais Técnicos:**
                Utilize a 'Smart MD Reader Tool' para buscar e analisar manuais técnicos da '{nome_maquina}'
                localizados em 'docs/manuais_maquinas/'. O objetivo é identificar componentes críticos,
                intervalos de manutenção recomendados pelo fabricante e procedimentos específicos.

            2.  **Pesquisa Técnica Aprofundada:**
                Utilize a 'Perplexity Web Research Tool' para realizar uma pesquisa online abrangente por:
                a) Manuais oficiais ou alternativos da máquina.
                b) Problemas comuns e modos de falha conhecidos para este modelo, correlacionando com o
                   tempo de uso de {tempo_uso_horas} horas.
                c) Recomendações de manutenção de fontes confiáveis (fabricantes, especialistas).

            {instrucao_analise_historico}

            4.  **Síntese e Avaliação de Risco:**
                Com base em todas as informações coletadas (manuais, pesquisa web e dados históricos se disponíveis),
                identifique os componentes mais críticos da '{nome_maquina}' e estime qualitativamente o
                risco de falha para cada um nos próximos {periodo_projecao_falha_dias} dias.

            5.  **Elaboração do Plano de Manutenção:**
                Recomende um plano de manutenção preventiva e preditiva detalhado, formatado como uma tabela Markdown.
                O plano deve listar ações, componentes, prioridade e intervalos sugeridos.

            6.  **Geração do Relatório Final:**
                Compile todas as seções acima em um relatório técnico completo e bem estruturado.
                O seu output final DEVE ser apenas o conteúdo deste relatório em formato Markdown.
        """)

        expected_output = dedent(f"""
            Um relatório técnico completo em formato Markdown sobre a manutenção preditiva para a '{nome_maquina}'.
            O relatório deve seguir estritamente a seguinte estrutura:

            # Relatório Técnico de Manutenção Preditiva

            **Máquina Analisada:** {nome_maquina}
            **Tempo de Uso Registrado:** {tempo_uso_horas} horas
            **Período de Projeção da Análise:** {periodo_projecao_falha_dias} dias

            ### 1. Resumo das Fontes de Informação e Metodologia
            (Descrição das fontes consultadas: manuais via SmartMDReader, pesquisa web via Perplexity, e se os dados históricos foram usados ou não.)

            ### 2. Componentes Críticos Identificados
            (Lista dos principais componentes da máquina e por que são considerados críticos.)

            ### 3. Análise de Risco de Falha para os Próximos {periodo_projecao_falha_dias} Dias
            (Análise de risco para cada componente crítico, com base no tempo de uso e informações coletadas.)

            ### 4. Plano de Manutenção Recomendado
            (Uma tabela Markdown com as colunas: 'Ação de Manutenção Sugerida', 'Componente(s)', 'Prioridade', 'Frequência/Intervalo Sugerido', 'Observações Adicionais'.)

            ### 5. Considerações Adicionais
            (Potenciais benefícios, limitações da análise, etc.)

            *(Nota: Este relatório é gerado com base nas melhores informações disponíveis. A inspeção física por um técnico qualificado é sempre recomendada.)*
        """)

        return Task(
            description=description,
            expected_output=expected_output,
            agent=agent  # O especialista_maquinas_agent
        )

    def gerar_conteudo_relatorio_manutencao(self,
                                            agent: Agent,
                                            context_tasks: List[Task]
                                            ) -> Task:
        """
        Define uma Task para o agente COMPILAR o CONTEÚDO do relatório de manutenção
        em formato Markdown, usando os resultados de todas as tarefas anteriores como contexto.
        O output desta task é a STRING do conteúdo Markdown.
        """
        return Task(
            description=dedent(f"""
                Sua tarefa final é consolidar todos os resultados do fluxo de análise de manutenção em um
                relatório abrangente e bem estruturado em formato Markdown.

                Você receberá no contexto os outputs de todas as tarefas anteriores, incluindo:
                - Dados da Simulação ou Paths de Arquivos Reais.
                - Resultados Detalhados da Análise Estatística (um dicionário complexo).
                - Informações sobre os Plots Gerados (uma lista de dicionários com caminhos).
                - Recomendações do Especialista em Máquinas (um texto em Markdown).

                **Ações a Serem Realizadas:**
                1.  Analise e extraia as informações mais importantes de cada um dos outputs no contexto.
                2.  Construa um único texto em formato Markdown que inclua as seguintes seções:
                    a. Introdução e Data da Análise.
                    b. Resumo das Estatísticas Gerais da Manutenção.
                    c. Principais Descobertas e Visualizações Chave (faça referência aos plots usando seus caminhos relativos).
                    d. Recomendações Completas do Especialista.
                    e. Conclusão Geral.

                Seu output deve ser APENAS a string completa contendo todo o relatório em Markdown.
                NÃO salve o arquivo, apenas gere o conteúdo de texto.
            """),
            agent=agent,
            context=context_tasks,
            expected_output="Uma única string de texto contendo o relatório completo e bem formatado em Markdown."
        )
