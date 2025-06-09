from crewai import Task, Agent  # Agent importado para type hinting
from textwrap import dedent
# Dict e Any para clareza no expected_output
from typing import Optional, List, Dict, Any

# Não há necessidade de importar as tools aqui. As descrições das tasks
# devem referenciar os NOMES das tools que o agente designado já possui.


class DataPreprocessingTasks:

    def carregar_dados_brutos(self,
                              agent: Agent,
                              input_file_path: str,
                              separator: str = ';',
                              encoding: str = 'latin1'
                              ) -> Task:
        """
        Define uma Task para o agente carregar dados brutos de um arquivo CSV.
        O agente deve usar sua 'CSV Loader Tool'.
        """
        return Task(
            description=dedent(f"""
                Sua principal responsabilidade é carregar os dados brutos do arquivo CSV localizado em '{input_file_path}'.
                Utilize a ferramenta 'CSV Loader Tool' que você possui.
                Ao chamar a ferramenta, configure os seguintes parâmetros obrigatórios:
                - file_path: '{input_file_path}'
                - separator: '{separator}'
                - encoding: '{encoding}'
                
                Certifique-se de que os dados sejam carregados corretamente. 
                O output desta tarefa DEVE SER o dicionário Python completo retornado pela 'CSV Loader Tool'.
                Este dicionário contém o status da operação e, em caso de sucesso, informações como 
                o caminho do arquivo, dimensões, nomes das colunas e uma amostra dos dados.
            """),
            expected_output=dedent(f"""
                Um dicionário Python detalhado, exatamente como retornado pela 'CSV Loader Tool'.
                Este dicionário DEVE incluir as seguintes chaves principais:
                - 'status': Uma string indicando o sucesso ou o tipo de erro (ex: "sucesso", "erro_arquivo_nao_encontrado", "erro_arquivo_vazio").
                - 'message': Uma string com uma mensagem descritiva da operação.
                - 'file_path': Uma string com o caminho do arquivo que foi processado (ou tentou ser): '{input_file_path}'.
                - 'shape' (OBRIGATÓRIO se status="sucesso"): Um dicionário com 'rows' (int) e 'columns' (int).
                - 'columns' (OBRIGATÓRIO se status="sucesso"): Uma lista de strings com os nomes das colunas.
                - 'data_sample' (OBRIGATÓRIO se status="sucesso"): Uma lista de dicionários, onde cada dicionário representa uma das primeiras linhas dos dados.
                
                Exemplo de estrutura de output em caso de SUCESSO:
                {{
                    "status": "sucesso",
                    "message": "CSV '{input_file_path}' carregado com sucesso.",
                    "file_path": "{input_file_path}",
                    "shape": {{"rows": 123, "columns": 8}},
                    "columns": ["ID_TALHAO", "DATA_PLANTIO", ...],
                    "data_sample": [
                        {{"ID_TALHAO": 1, "DATA_PLANTIO": "2022-01-15", ...}},
                        {{...}}
                    ]
                }}
                Exemplo de estrutura de output em caso de ERRO:
                {{
                    "status": "erro_arquivo_nao_encontrado",
                    "message": "Erro Crítico: Arquivo CSV não encontrado em '{input_file_path}'.",
                    "file_path": "{input_file_path}"
                }}
            """),
            agent=agent
        )

    def limpar_dados_essenciais(self,
                                agent: Agent,
                                # Task anterior (carregar_dados_brutos)
                                context_tasks: List[Task],
                                rename_cols_to_snake: bool = True,
                                handle_nulls: bool = True,
                                categorical_null_fill: str = 'DESCONHECIDO_NA_LIMPEZA',  # Default específico
                                numeric_null_strategy: str = 'median',  # 'median' ou 'mean'
                                remove_duplicates: bool = True
                                ) -> Task:
        """
        Define uma Task para o agente realizar a limpeza essencial dos dados carregados.
        O agente deve usar sua 'General Data Cleaning Tool'.
        """
        return Task(
            description=dedent(f"""
                Sua tarefa é realizar uma limpeza essencial nos dados que foram carregados pela tarefa anterior.
                O resultado da tarefa anterior (disponível no contexto) é um dicionário.
                Você DEVE extrair a lista de dicionários de dados da chave 'data_sample' (ou de uma chave como 
                'full_data_list_of_dicts' se a tarefa anterior tiver sido instruída a retornar os dados completos) 
                desse resultado para usar como input para a limpeza. Se o status da tarefa anterior indicar erro,
                você deve reportar a falha e não prosseguir.

                Utilize a ferramenta 'General Data Cleaning Tool' com os seguintes parâmetros:
                - data: (A lista de dicionários extraída do contexto da tarefa anterior)
                - rename_cols_to_snake: {rename_cols_to_snake}
                - handle_nulls: {handle_nulls}
                - categorical_null_fill: '{categorical_null_fill}'
                - numeric_null_strategy: '{numeric_null_strategy}'
                - remove_duplicates: {remove_duplicates}
                
                O output desta tarefa DEVE SER o dicionário Python completo retornado pela 'General Data Cleaning Tool'.
            """),
            agent=agent,
            context=context_tasks,
            expected_output=dedent(f"""
                Um dicionário Python detalhado, exatamente como retornado pela 'General Data Cleaning Tool'.
                Este dicionário DEVE incluir:
                - 'status': (ex: "sucesso", "erro_dados_entrada", "aviso_dataframe_vazio").
                - 'message': Mensagem descritiva da operação de limpeza.
                - 'cleaned_data' (OBRIGATÓRIO se status="sucesso" ou "aviso_dataframe_vazio"): Uma lista de dicionários representando os dados limpos.
                - 'original_rows' (se sucesso): Número de linhas antes da limpeza.
                - 'cleaned_rows' (se sucesso): Número de linhas após a limpeza.
                - 'columns_after_cleaning' (se sucesso): Lista de nomes de colunas após a limpeza.
                
                Exemplo (sucesso): 
                {{
                    "status": "sucesso", 
                    "message": "Limpeza de dados concluída. Shape original: (X, Y), shape final: (A, B).", 
                    "cleaned_data": [{{'col_limpa1': 'val1', ...}}, ...],
                    "original_rows": X,
                    "cleaned_rows": A,
                    "columns_after_cleaning": ["col_limpa1", ...]
                }}
            """)
        )

    def limpar_e_preparar_dataset_principal(self,  # Nome do método mais direto
                                            agent: Agent,  # engenheiro_dados_agent
                                            file_path_dataset_entrada: str,
                                            # O output da task de validação de qualidade será o contexto
                                            context_validacao_qualidade_task: Task,
                                            file_path_csv_limpo_output: str,
                                            output_report_markdown_path: str,
                                            file_path_book_dados: str = "docs/book_dados.md"
                                            ) -> Task:
        """
        Define uma Task de alto nível para o Engenheiro de Dados executar um pipeline
        completo de limpeza e pré-processamento no dataset principal de talhões,
        guiado por um relatório de validação de qualidade e um dicionário de dados.
        """

        description = dedent(f"""
            Sua missão crítica é realizar a limpeza e o pré-processamento completos do dataset principal de talhões,
            localizado em '{file_path_dataset_entrada}'. Esta tarefa é fundamental e DEVE ser rigorosamente guiada
            pelas descobertas e recomendações do relatório de validação de qualidade (disponível no contexto da
            tarefa '{context_validacao_qualidade_task.description[:50].strip()}...') e pelas definições
            e regras de negócio estabelecidas no dicionário de dados em '{file_path_book_dados}'.

            **Passos Detalhados Obrigatórios:**

            1.  **Consulta à Documentação:**
                - Utilize a 'Smart MD Reader Tool' para ler e interpretar o relatório de validação de qualidade.
                - Consulte também o '{file_path_book_dados}' para confirmar os nomes padrão das colunas,
                  tipos de dados esperados e faixas de valores plausíveis.

            2.  **Carregamento e Execução de Limpeza:**
                - Utilize a 'Code Interpreter Tool' para escrever e executar um script Python. Este script deve:
                  a. Carregar o dataset de entrada ('{file_path_dataset_entrada}') para um DataFrame pandas.
                  b. **Remoção de Duplicatas:** Remover linhas duplicatas exatas.
                  c. **Padronização de Nomes:** Renomear colunas para o padrão definido no `book_dados.md` (provavelmente snake_case).
                  d. **Correção de Tipos de Dados:** Converter cada coluna para o tipo correto (numérico, data, texto)
                     conforme o `book_dados.md`. Use `pd.to_datetime(..., errors='coerce')` para datas.
                  e. **Tratamento de Valores Ausentes (NaN):** Para cada coluna com nulos, aplique a estratégia
                     recomendada no relatório de validação (ex: imputação pela mediana, média, moda, ou um valor
                     constante como 'DESCONHECIDO').
                  f. **Tratamento de Outliers:** Para colunas numéricas chave (ex: TCH, ATR), aplique a
                     estratégia de tratamento de outliers recomendada (ex: winsorização, substituição pelo limite),
                     baseada nos limites de plausibilidade do `book_dados.md` ou em métodos estatísticos (ex: IQR).
                  g. **Salvamento do Dataset Limpo:** Salvar o DataFrame final processado no caminho
                     '{file_path_csv_limpo_output}' usando `sep=';'` e `encoding='utf-8'`.

            3.  **Geração do Relatório de Limpeza:**
                - Prepare um relatório detalhado em Markdown documentando CADA AÇÃO realizada.
                - Para cada passo (remoção de duplicatas, renomeação, correção de tipos, tratamento de nulos, tratamento de outliers),
                  documente o que foi feito, a justificativa (baseada no relatório de validação ou `book_dados.md`),
                  e o impacto quantitativo (ex: "Removidas 5 linhas duplicadas.", "Imputados 12 valores nulos na coluna X com a mediana.",
                  "25 valores na coluna Y foram ajustados pelo método de winsorização.").
                - Inclua o shape do dataset antes e depois da limpeza.
                - Utilize a 'Markdown Saver Tool' para salvar este relatório em '{output_report_markdown_path}'.

            O output final desta tarefa deve ser um dicionário consolidado confirmando todos os artefatos salvos.
        """)

        return Task(
            description=description,
            expected_output=dedent(f"""
                Um dicionário Python estruturado confirmando a conclusão bem-sucedida do pipeline de limpeza.
                O dicionário DEVE incluir as seguintes chaves principais:
                - 'status': "sucesso" ou um tipo de erro.
                - 'message': Mensagem descritiva da operação geral.
                - 'cleaned_dataset_path' (se sucesso): O caminho completo para o arquivo CSV final
                  com os dados limpos e pré-processados (deve ser '{file_path_csv_limpo_output}').
                - 'cleaning_report_path' (se sucesso): O caminho completo para o relatório Markdown
                  que detalha todo o processo de limpeza (deve ser '{output_report_markdown_path}').
                
                Exemplo de output de sucesso:
                {{
                    "status": "sucesso",
                    "message": "Pipeline de limpeza e pré-processamento concluído com sucesso.",
                    "cleaned_dataset_path": "{file_path_csv_limpo_output}",
                    "cleaning_report_path": "{output_report_markdown_path}"
                }}
            """),
            agent=agent,  # O engenheiro_dados_agent
            # Depende do relatório da task de validação
            context=[context_validacao_qualidade_task],
            async_execution=False
        )

    def validar_qualidade_dos_dados(self,  # Nome do método
                                    agent: Agent,  # analista_dados_agent ou engenheiro_dados_agent
                                    file_path_dataset_principal: str,
                                    output_report_markdown_path: str,
                                    colunas_chave_numericas_para_faixa: List[str],
                                    colunas_chave_categoricas_para_unicos: List[str],
                                    file_path_book_dados: str = "docs/book_dados.md"
                                    ) -> Task:
        """
        Define uma Task para o agente realizar uma validação completa da qualidade dos dados
        de um dataset, guiado por um dicionário de dados, e gerar um relatório com
        diagnósticos e recomendações de limpeza.
        """

        desc_num_cols = ', '.join(
            [f"'{c}'" for c in colunas_chave_numericas_para_faixa])
        desc_cat_cols = ', '.join(
            [f"'{c}'" for c in colunas_chave_categoricas_para_unicos])

        description = dedent(f"""
            Sua missão é realizar uma validação completa da qualidade dos dados no arquivo CSV localizado em
            '{file_path_dataset_principal}'. Sua análise deve ser rigorosamente guiada pelo dicionário de dados
            disponível em '{file_path_book_dados}'. O objetivo é produzir um relatório de diagnóstico que servirá
            de base para a etapa de limpeza de dados.

            **Passos Detalhados da Validação e Geração do Relatório:**

            1.  **Consulta ao Dicionário de Dados:** Utilize a 'Smart MD Reader Tool' para extrair as regras
                (tipo de dado, faixas de valores, categorias válidas) do '{file_path_book_dados}'
                para as colunas chave ({desc_num_cols} e {desc_cat_cols}).

            2.  **Sumarização Inicial do Dataset:** Utilize a 'Advanced CSV Data Tool' com a operação 'get_summary'
                no arquivo '{file_path_dataset_principal}'. Inclua a contagem de valores únicos para as
                colunas categóricas chave.

            3.  **Análise Detalhada e Comparação:** Com base no sumário da ferramenta e nas regras do dicionário de dados:
                a.  Analise e reporte o percentual de valores ausentes (NaNs) para cada coluna.
                b.  Compare os tipos de dados atuais com os esperados e liste as inconsistências.
                c.  Para as colunas numéricas chave, compare os valores min/max com as faixas esperadas e
                    liste os outliers.
                d.  Para as colunas categóricas chave, compare os valores únicos encontrados com as categorias
                    válidas e liste os valores inesperados.

            4.  **Elaboração do Relatório de Qualidade:** Compile todas as suas descobertas em um relatório
                detalhado em Markdown. Para cada problema identificado, forneça uma **recomendação clara**
                para a etapa de limpeza. Utilize a 'Markdown Saver Tool' para salvar este relatório em
                '{output_report_markdown_path}'.
            
            O output final desta tarefa DEVE SER o dicionário retornado pela 'Markdown Saver Tool'.
        """)

        expected_output = dedent(f"""
            Um dicionário Python estruturado, conforme retornado pela 'Markdown Saver Tool', confirmando
            o sucesso do salvamento do relatório de validação de qualidade.
            O dicionário DEVE incluir as seguintes chaves principais:
            - 'status': "sucesso" ou um tipo de erro.
            - 'message': Mensagem descritiva da operação.
            - 'file_path': Caminho completo para o relatório Markdown salvo
              (deve ser '{output_report_markdown_path}').

            O conteúdo do arquivo Markdown salvo deve ser um relatório de validação de dados
            abrangente, com seções para Valores Ausentes, Tipos de Dados, Análise de Faixas de Valores,
            Análise de Valores Categóricos, e finalizando com um Diagnóstico Geral e Recomendações
            claras para a próxima etapa de limpeza.
        """)

        return Task(
            description=description,
            expected_output=expected_output,
            agent=agent,
            async_execution=False
        )

    def aplicar_engenharia_features_dominio(self,
                                            agent: Agent,
                                            # Task anterior (limpar_dados_essenciais)
                                            context_tasks: List[Task],
                                            date_conversion_specs: Optional[List[Dict[str, str]]] = None,
                                            cycle_feature_spec: Optional[Dict[str, str]] = None
                                            ) -> Task:
        """
        Define uma Task para aplicar engenharia de features específica do domínio agrícola.
        O agente usará sua 'Agricultural Data Feature Engineering Tool'.
        """
        date_specs_desc = f"Use as seguintes especificações para conversão de datas: {date_conversion_specs}." if date_conversion_specs else "Nenhuma especificação de conversão de data explícita foi fornecida; a ferramenta tentará conversões automáticas para colunas contendo 'data' no nome, se aplicável."
        cycle_spec_desc = f"Use a seguinte especificação para criar a feature de ciclo: {cycle_feature_spec}." if cycle_feature_spec else "Nenhuma especificação para criar feature de ciclo foi fornecida (não crie esta feature)."

        return Task(
            description=dedent(f"""
                Sua responsabilidade é aplicar engenharia de features nos dados limpos pela tarefa anterior.
                O resultado da tarefa anterior (disponível no contexto) é um dicionário que contém 
                os dados limpos na chave 'cleaned_data' (uma lista de dicionários). Você DEVE usar esses dados.

                Utilize a ferramenta 'Agricultural Data Feature Engineering Tool' com os seguintes parâmetros:
                - data: (A lista de dicionários 'cleaned_data' do contexto da tarefa anterior).
                - date_conversion_specs: {date_conversion_specs if date_conversion_specs else "None (deixe a ferramenta tentar automaticamente se aplicável)"}.
                - cycle_feature_spec: {cycle_feature_spec if cycle_feature_spec else "None (não crie features de ciclo a menos que especificado aqui)"}.
                
                Detalhes das instruções:
                {date_specs_desc}
                {cycle_spec_desc}
                (Nota: Não realize normalização ou encoding de variáveis categóricas nesta etapa, pois isso será feito pelo PyCaret).
                
                O output desta tarefa DEVE SER o dicionário Python completo retornado pela 'Agricultural Data Feature Engineering Tool'.
            """),
            agent=agent,
            context=context_tasks,
            expected_output=dedent(f"""
                Um dicionário Python detalhado, conforme retornado pela 'Agricultural Data Feature Engineering Tool'.
                Este dicionário DEVE incluir:
                - 'status': (ex: "sucesso", "erro_input_invalido", etc.)
                - 'message': Mensagem descritiva.
                - 'transformed_data_sample' (OBRIGATÓRIO se status="sucesso"): Uma amostra dos dados com as novas features (lista de dicionários).
                - 'transformed_data_shape' (se sucesso): Dicionário com 'rows' e 'columns' dos dados transformados.
                - 'transformed_columns' (se sucesso): Lista de nomes de colunas após a engenharia de features.
                
                Exemplo (sucesso): 
                {{
                    "status": "sucesso", 
                    "message": "Engenharia de features aplicada com sucesso.", 
                    "transformed_data_sample": [{{'col_nova1': 'valX', ...}}, ...],
                    "transformed_data_shape": {{"rows": N, "columns": M}},
                    "transformed_columns": ["col_nova1", ...]
                }}
            """)
        )

    def salvar_dados_preprocessados_final(self,
                                          agent: Agent,
                                          # Task anterior (aplicar_engenharia_features)
                                          context_tasks: List[Task],
                                          output_file_path: str,
                                          separator: str = ';',
                                          encoding: str = 'utf-8'  # UTF-8 é um bom default para salvar
                                          ) -> Task:
        """
        Define uma Task para salvar o DataFrame final, após todas as etapas de pré-processamento
        e engenharia de features, em um arquivo CSV.
        O agente usará sua 'CSV Saver Tool'.
        """
        return Task(
            description=dedent(f"""
                Sua tarefa final neste pipeline de pré-processamento é salvar os dados transformados.
                O resultado da tarefa de engenharia de features anterior (disponível no contexto) é um dicionário.
                Você DEVE extrair os dados transformados da chave 'transformed_data_sample' 
                (ou de uma chave como 'full_transformed_data' se a ferramenta de features retornar todos os dados) 
                desse resultado. Esses dados estarão no formato de lista de dicionários.

                Utilize a 'CSV Saver Tool' para salvar esses dados no seguinte caminho: '{output_file_path}'.
                Configure a ferramenta com os seguintes parâmetros:
                - output_path: '{output_file_path}'
                - data: (A lista de dicionários extraída do contexto da tarefa anterior).
                - separator: '{separator}'
                - encoding: '{encoding}'
                - index: False (Não inclua o índice do DataFrame no arquivo salvo).
                
                O output desta tarefa DEVE SER o dicionário Python completo retornado pela 'CSV Saver Tool'.
            """),
            agent=agent,
            context=context_tasks,
            expected_output=dedent(f"""
                Um dicionário Python retornado pela 'CSV Saver Tool', indicando o status da operação 
                de salvamento e o caminho do arquivo. O dicionário DEVE incluir:
                - 'status': (ex: "sucesso", "erro_dados_ausentes", "erro_ao_salvar").
                - 'message': Mensagem descritiva (ex: "Sucesso: Dados salvos em CSV...").
                - 'file_path': Caminho completo do arquivo CSV salvo ('{output_file_path}').
                
                Exemplo (sucesso): 
                {{
                    "status": "sucesso", 
                    "message": "Sucesso: Dados salvos em CSV com X linhas e Y colunas em '{output_file_path}'.", 
                    "file_path": "{output_file_path}"
                }}
            """)
        )

    def integrar_dados_climaticos_por_ciclo(self,  # Nome do método mais direto
                                            agent: Agent,  # engenheiro_dados_agent
                                            file_path_talhoes_limpo: str,
                                            file_path_clima_original: str,
                                            file_path_dataset_integrado_output: str,
                                            output_report_markdown_path: str,
                                            # Parâmetros para guiar as tools e a lógica do agente
                                            col_id_talhao: str = 'ID_TALHAO',  # Chave principal de junção
                                            col_estacao_clima: str = 'CD_POSTOMETEO',  # Chave de estação nos dois datasets
                                            col_dt_inicio_ciclo: str = 'DATA_INICIO_CICLO',
                                            col_dt_fim_ciclo: str = 'DATA_FIM_CICLO',
                                            col_dt_clima: str = 'DT_MOVIMENTO',
                                            # Especificações de agregação para a ClimateAggregatorTool
                                            vars_climaticas_agg_specs: Optional[List[Dict[str, str]]] = None,
                                            # Colunas adicionais para a junção, se necessário (ex: SAFRA)
                                            colunas_adicionais_join: Optional[List[str]] = None
                                            ) -> Task:
        """
        Define uma Task para o Engenheiro de Dados integrar dados climáticos, agregados por
        ciclo de cultura, a um dataset principal de talhões.
        """

        # Define um default para as especificações de agregação se não forem fornecidas
        if vars_climaticas_agg_specs is None:
            vars_climaticas_agg_specs = [
                {'nome_original': 'VL_PRECIPITACAO',
                    'nome_novo': 'SOMA_CHUVA_CICLO_mm', 'agg_method': 'sum'},
                {'nome_original': 'VL_TEMPERATURAMED',
                    'nome_novo': 'MEDIA_TEMP_MEDIA_CICLO_C', 'agg_method': 'mean'},
                {'nome_original': 'VL_TEMPERATURAMAX',
                    'nome_novo': 'MAX_TEMP_MAX_CICLO_C', 'agg_method': 'max'}
            ]

        variaveis_desc_str = "; ".join(
            [f"'{spec['nome_original']}' como '{spec['nome_novo']}' (agregação: {spec.get('agg_method', 'mean')})" for spec in vars_climaticas_agg_specs]
        )

        description = dedent(f"""
            Sua missão é realizar uma integração de dados complexa, enriquecendo o dataset de talhões
            com variáveis climáticas que foram agregadas para o ciclo de cultura específico de cada talhão.

            **Contexto dos Arquivos:**
            - Dataset Principal (Talhões Limpos): '{file_path_talhoes_limpo}'
            - Dataset de Clima (Dados Brutos Diários): '{file_path_clima_original}'

            **Passos Detalhados da Integração:**

            1.  **Consulta ao Dicionário de Dados:**
                - Utilize a 'Smart MD Reader Tool' para consultar 'docs/book_dados.md'. Confirme o significado
                  e formato das colunas chave: '{col_id_talhao}', '{col_estacao_clima}', '{col_dt_inicio_ciclo}' e '{col_dt_fim_ciclo}'.

            2.  **Carregamento dos Datasets Iniciais:**
                - Utilize a 'CSV Loader Tool' para carregar os dois datasets de entrada:
                  '{file_path_talhoes_limpo}' e '{file_path_clima_original}'. O output da ferramenta
                  para cada um será um dicionário. Você precisará dos dados (provavelmente da chave
                  'data_sample' ou uma chave de dados completos) para as próximas etapas.

            3.  **Agregação de Dados Climáticos por Ciclo:**
                - **Desafio Principal:** Você precisa agregar as variáveis climáticas para o intervalo de datas
                  definido por '{col_dt_inicio_ciclo}' e '{col_dt_fim_ciclo}' para CADA talhão.
                - **Estratégia Sugerida:** Utilize a 'Climate Aggregator Tool'. Esta ferramenta foi projetada para
                  agregar dados em um ÚNICO intervalo de datas por vez. Para resolver esta tarefa, você precisará
                  de um plano:
                    a.  Iterar sobre cada linha (ou grupo de talhão/ciclo único) do seu DataFrame de talhões.
                    b.  Para cada linha, extrair as datas de início e fim do ciclo e o ID da estação climática.
                    c.  Chamar a 'Climate Aggregator Tool' com `modo='intervalo'`, passando o `dt_inicio` e `dt_fim`
                        do ciclo atual e filtrando para a estação climática correta.
                    d.  Coletar os resultados de cada chamada.
                - **AVISO:** Esta abordagem iterativa pode ser lenta. Execute-a com cuidado. Se você tiver uma
                  ferramenta que possa fazer essa agregação por grupo de forma vetorizada, use-a.
                  As variáveis a serem agregadas são: {variaveis_desc_str}.
                - O resultado desta etapa deve ser um novo DataFrame contendo as chaves de junção
                  (ex: '{col_id_talhao}' {f"e {colunas_adicionais_join}" if colunas_adicionais_join else ''})
                  e as novas colunas climáticas agregadas.

            4.  **Junção (Join) dos Dados Agregados ao Dataset de Talhões:**
                - Utilize a 'Productivity and Climate Data Join Tool' para realizar a junção (merge)
                  entre o dataset de talhões original e o DataFrame de dados climáticos agregados (gerado no passo 3).
                - A junção deve ser feita usando as chaves apropriadas (provavelmente '{col_id_talhao}'
                  {f"e {colunas_adicionais_join}" if colunas_adicionais_join else ''}).

            5.  **Salvamento do Dataset Integrado:**
                - O resultado da junção é o seu dataset final enriquecido.
                - Utilize a 'CSV Saver Tool' para salvar este dataset final no caminho: '{file_path_dataset_integrado_output}'.

            6.  **Geração de Relatório de Integração:**
                - Prepare um breve relatório em Markdown, salvo em '{output_report_markdown_path}' usando a 'Markdown Saver Tool'.
                - O relatório deve confirmar a conclusão, o número de linhas e colunas antes e depois da junção,
                  os nomes das novas colunas climáticas adicionadas, e uma amostra (head) do dataset integrado.

            O output final desta tarefa complexa deve ser um dicionário consolidando os caminhos dos arquivos salvos.
        """)

        return Task(
            description=description,
            expected_output=dedent(f"""
                Um dicionário Python estruturado confirmando a conclusão bem-sucedida de todo o processo de integração.
                O dicionário DEVE incluir as seguintes chaves principais:
                - 'status': "sucesso" ou um tipo de erro.
                - 'message': Mensagem descritiva da operação geral.
                - 'integrated_dataset_path' (se sucesso): O caminho completo para o arquivo CSV final
                  com os dados integrados (deve ser '{file_path_dataset_integrado_output}').
                - 'integration_report_path' (se sucesso): O caminho completo para o relatório Markdown
                  que descreve o processo (deve ser '{output_report_markdown_path}').

                Exemplo de output de sucesso:
                {{
                    "status": "sucesso",
                    "message": "Integração de dados climáticos por ciclo concluída. Dataset final e relatório gerados.",
                    "integrated_dataset_path": "{file_path_dataset_integrado_output}",
                    "integration_report_path": "{output_report_markdown_path}"
                }}
            """),
            agent=agent,
            async_execution=False
        )

    def filtrar_e_exportar_dados(self,  # Nome do método
                                 agent: Agent,  # engenheiro_dados_agent ou analista_dados_agent
                                 input_file_path: str,
                                 filter_query: str,  # Ex: "QT_TCH_REALIZADO > 90 and NM_VARIEDADE == 'CTC9001'"
                                 output_file_path: str,
                                 # Parâmetro opcional se o agente precisar consultar o nome de uma coluna
                                 colunas_para_verificar_no_dicionario: Optional[List[str]] = None,
                                 file_path_book_dados: str = "docs/book_dados.md"
                                 ) -> Task:
        """
        Define uma Task para o agente filtrar um dataset CSV com base em uma query
        e exportar o resultado para um novo arquivo CSV. A task pode incluir uma
        etapa opcional de consulta ao dicionário de dados.
        """

        # Lógica para construir a instrução sobre a consulta ao dicionário de dados
        instrucao_consulta_book = ""
        if colunas_para_verificar_no_dicionario:
            cols_str = ', '.join(
                [f"'{c}'" for c in colunas_para_verificar_no_dicionario])
            instrucao_consulta_book = dedent(f"""
            1.  **Consulta ao Dicionário de Dados (se necessário):** Antes de aplicar o filtro,
                utilize sua 'Smart MD Reader Tool' para consultar o arquivo '{file_path_book_dados}'.
                Verifique as definições e os nomes exatos das colunas mencionadas na query de filtro,
                especialmente {cols_str}, para garantir que sua query esteja correta.
            """)
        else:
            instrucao_consulta_book = "1.  **Consulta ao Dicionário de Dados:** Este passo é opcional, mas recomendado se você tiver dúvidas sobre os nomes das colunas."

        description = dedent(f"""
            Sua missão é filtrar um subconjunto de dados do arquivo CSV localizado em
            '{input_file_path}' e exportar o resultado para um novo arquivo.

            **Passos Detalhados:**
            {instrucao_consulta_book}

            2.  **Filtragem e Exportação de Dados:**
                Utilize sua ferramenta 'Advanced CSV Data Tool' com a operação 'filter_data'.
                Configure a ferramenta com os seguintes parâmetros:
                - file_path: '{input_file_path}'
                - operation: 'filter_data'
                - filter_query: "{filter_query}"
                - output_path: '{output_file_path}'
            
            A ferramenta 'Advanced CSV Data Tool' é responsável por carregar o arquivo de entrada,
            aplicar a query de filtro e salvar o resultado diretamente no caminho de saída especificado.
            
            O output desta tarefa DEVE SER o dicionário completo retornado pela ferramenta.
        """)

        return Task(
            description=description,
            expected_output=dedent(f"""
                Um dicionário Python detalhado, conforme retornado pela 'Advanced CSV Data Tool' para
                a operação 'filter_data'. Este dicionário DEVE incluir, no mínimo, as seguintes chaves:
                - 'status': "sucesso" ou um tipo de erro (ex: "erro_leitura_csv", "erro_ao_salvar").
                - 'message': Mensagem descritiva da operação.
                - 'original_shape': Dicionário com 'rows' e 'columns' do dataset original.
                - 'filtered_shape': Dicionário com 'rows' e 'columns' do dataset após o filtro.
                - 'filter_query_applied': A string da query que foi aplicada.
                - 'output_file_path' (se sucesso): O caminho completo para o novo arquivo CSV salvo
                  (deve ser '{output_file_path}').

                Exemplo de output de sucesso:
                {{
                    "status": "sucesso",
                    "operation": "filter_data",
                    "original_shape": {{"rows": 10000, "columns": 50}},
                    "filtered_shape": {{"rows": 500, "columns": 50}},
                    "filter_query_applied": "{filter_query}",
                    "output_file_path": "{output_file_path}",
                    "save_status_message": "Sucesso: CSV salvo em {output_file_path}"
                }}
            """),
            agent=agent,
            async_execution=False
        )
