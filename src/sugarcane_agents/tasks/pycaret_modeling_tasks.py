from crewai import Task, Agent  # Agent importado para type hinting
from textwrap import dedent
from typing import List, Optional, Dict, Any  # Tipagem completa

# Não há necessidade de importar as tools aqui.
# As descrições das tasks devem referenciar os NOMES das tools que o agente designado já possui.


class PyCaretModelingTasks:

    def train_evaluate_model(self,
                             agent: Agent,
                             input_data_path: str,
                             target_column: str,  # <<< Parâmetro chave que torna a task reutilizável
                             model_name_prefix: str,
                             pycaret_models_store_path: str,
                             model_type: str = 'regression',
                             budget_time_minutes: Optional[int] = 5,
                             evaluation_metric: Optional[str] = None,
                             include_models: Optional[List[str]] = None,
                             exclude_models: Optional[List[str]] = None,
                             # Parâmetros de setup
                             train_size: float = 0.7,
                             preprocess: bool = True,
                             numeric_imputation: str = 'mean',
                             categorical_imputation: str = 'mode',
                             fold_strategy: str = 'kfold',
                             fold: int = 5
                             ) -> Task:
        """
        Define uma Task para o agente treinar e avaliar um modelo de forma automatizada
        usando a 'PyCaret Model Trainer and Evaluator Tool'. A task é genérica e pode ser
        usada para qualquer variável alvo (target_column).
        """
        return Task(
            description=dedent(f"""
                Sua missão como Cientista de Dados é conduzir um pipeline completo de AutoML para
                o dataset localizado em '{input_data_path}', com o objetivo de prever a coluna alvo '{target_column}'.
                O tipo de problema de modelagem é '{model_type}'.

                Utilize a ferramenta 'PyCaret Model Trainer and Evaluator Tool' com todos os parâmetros
                fornecidos para esta task (input_data_path, target_column, pycaret_models_store_path,
                model_name_prefix, model_type, budget_time_minutes, evaluation_metric, include_models,
                exclude_models, e todos os parâmetros de setup como train_size, preprocess, etc.).

                A ferramenta irá automatizar o setup do PyCaret, a comparação de modelos, a otimização
                do melhor modelo, a finalização e o salvamento do pipeline treinado e dos plots de avaliação.
                O output desta tarefa DEVE SER o dicionário Python completo retornado pela ferramenta.
            """),
            expected_output=dedent(f"""
                Um dicionário Python detalhado, conforme retornado pela 'PyCaret Model Trainer and Evaluator Tool'.
                Este dicionário DEVE incluir 'status', 'message', 'model_saved_path', 'best_model_type_selected',
                'tuned_model_type', 'final_model_type_trained', e um sub-dicionário 'evaluation_results'
                com métricas e caminhos para os plots gerados.
            """),
            agent=agent
        )

    def generate_model_report(self,
                              agent: Agent,  # report_writer_agent
                              # Task anterior (train_evaluate_model)
                              context_tasks: List[Task],
                              target_variable_name: str,
                              model_name_prefix_for_report: str,  # Para consistência no nome do relatório
                              output_report_markdown_path: str,
                              output_metrics_json_path: str
                              ) -> Task:
        """
        Define uma Task para gerar um relatório técnico em Markdown e um JSON de métricas
        a partir dos resultados do treinamento do modelo PyCaret.
        """
        return Task(
            description=dedent(f"""
                Sua missão é compilar um relatório técnico detalhado sobre o modelo de machine learning
                treinado para a variável alvo '{target_variable_name}' com o prefixo de nome '{model_name_prefix_for_report}'.
                
                Você DEVE utilizar o output da tarefa de treinamento anterior (disponível no contexto).
                Esse output é um dicionário que contém as seguintes informações cruciais:
                - 'model_saved_path': O caminho do arquivo .pkl do modelo salvo.
                - 'best_model_type_selected', 'tuned_model_type', 'final_model_type_trained': Os tipos de modelo.
                - 'evaluation_results': Um dicionário com:
                    - 'holdout_metrics' (ou 'all_data_metrics'): Lista de dicionários das métricas.
                    - 'best_model_details_str': String do pipeline do modelo.
                    - 'plot_paths_generated': Dicionário com os caminhos dos plots de avaliação.

                Ações a serem realizadas:
                1.  **Gerar Conteúdo Markdown:** Com base nas informações do contexto, crie um texto em Markdown.
                    Este relatório deve incluir:
                    a. Introdução: Objetivo da modelagem, variável alvo '{target_variable_name}'.
                    b. Modelo Selecionado: Detalhes sobre o tipo do modelo final treinado.
                    c. Caminho do Modelo Salvo: Indique o 'model_saved_path'.
                    d. Métricas de Performance Principais: Apresente as métricas mais relevantes do holdout (ou do treino) de forma clara.
                    e. Detalhes do Pipeline do Modelo: Inclua a 'best_model_details_str'.
                    f. Visualizações de Avaliação: Incorpore referências (usando caminhos relativos corretos, assumindo que os plots
                       estão em um subdiretório como '../pycaret_artifacts/plots/' relativo ao local deste relatório Markdown)
                       para os plots listados em 'plot_paths_generated'.
                    g. Conclusão sobre o modelo.
                2.  **Salvar Relatório Markdown:** Utilize a 'Markdown Saver Tool' para salvar este conteúdo no caminho:
                    '{output_report_markdown_path}'.
                3.  **Extrair e Salvar Métricas em JSON:** Extraia as métricas principais do dicionário 'evaluation_results'
                    (de 'holdout_metrics' ou 'all_data_metrics') e crie um novo dicionário contendo apenas essas métricas.
                    Utilize a 'JSON Data Saver Tool' para salvar este dicionário de métricas no caminho:
                    '{output_metrics_json_path}'.

                O output desta tarefa DEVE SER um dicionário consolidando os resultados das operações de salvamento.
            """),
            agent=agent,
            context=context_tasks,
            expected_output=dedent(f"""
                Um dicionário Python confirmando o sucesso das operações de salvamento.
                O dicionário DEVE incluir as seguintes chaves principais:
                - 'status': "sucesso" ou tipo de erro.
                - 'message': Mensagem descritiva.
                - 'path_markdown_report' (se sucesso): Caminho completo do relatório Markdown salvo ('{output_report_markdown_path}').
                - 'path_metrics_json' (se sucesso): Caminho completo do arquivo JSON de métricas salvo ('{output_metrics_json_path}').
                
                Exemplo (sucesso):
                {{
                    "status": "sucesso",
                    "message": "Relatório Markdown e métricas JSON salvos com sucesso.",
                    "path_markdown_report": "{output_report_markdown_path}",
                    "path_metrics_json": "{output_metrics_json_path}"
                }}
            """)
        )

    def predict_with_model(self,
                           agent: Agent,  # cientista_dados_agent
                           model_pipeline_path: str,  # Caminho para o .pkl do modelo
                           new_data_path: str,  # Caminho para o CSV com novos dados
                           # output_predictions_csv_path: Optional[str] = None # A tool não salva CSV por padrão
                           # Se a tool de predição for modificada para salvar, este path seria usado.
                           ) -> Task:
        """
        Define uma Task para carregar um modelo PyCaret treinado e realizar predições
        em novos dados.
        """
        return Task(
            description=dedent(f"""
                Sua tarefa é utilizar um modelo PyCaret previamente treinado para gerar predições em um novo conjunto de dados.
                O pipeline do modelo treinado está salvo no arquivo .pkl em: '{model_pipeline_path}'.
                Os novos dados para os quais as predições devem ser feitas estão no arquivo CSV em: '{new_data_path}'.
                (A sua 'PyCaret Model Predictor Tool' deve carregar este CSV internamente, usando sep=';' e encoding='latin1' como padrão).

                Utilize a 'PyCaret Model Predictor Tool' com os seguintes parâmetros:
                - model_pipeline_path_with_pkl: '{model_pipeline_path}'
                - new_data_input: '{new_data_path}'
                - input_data_type: 'path' 

                O output desta tarefa DEVE SER o dicionário Python completo retornado pela ferramenta,
                contendo as predições e uma amostra do DataFrame com as predições.
            """),
            agent=agent,
            expected_output=dedent(f"""
                Um dicionário Python detalhado, conforme retornado pela 'PyCaret Model Predictor Tool'.
                Este dicionário DEVE incluir:
                - 'status': "sucesso" ou tipo de erro.
                - 'message': Mensagem descritiva.
                - 'predictions_output' (se sucesso): Uma lista de dicionários, onde cada dicionário 
                  contém a predição (ex: {{'prediction': valor_predito}}).
                - 'predictions_dataframe_sample' (se sucesso): Uma amostra (lista de dicionários)
                  do DataFrame completo que inclui os dados originais e a(s) coluna(s) de predição.
                
                Exemplo (sucesso):
                {{
                    "status": "sucesso",
                    "message": "Predições realizadas com sucesso.",
                    "predictions_output": [{{'prediction': 120.5}}, {{'prediction': 150.2}}, ...],
                    "predictions_dataframe_sample": [{{'feature1': 'a', 'prediction': 120.5}}, ...]
                }}
            """)
        )

    def interpretar_modelo_preditivo(self,  # Nome sugerido para o método
                                     agent: Agent,  # cientista_dados_agent
                                     modelo_a_interpretar_path: str,
                                     tipo_modelo_interpretar: str,  # 'TCH' ou 'ATR'
                                     # Dataset (ex: de teste)
                                     file_path_dados_para_interpretacao: str,
                                     output_folder_interpretacao: str,  # Diretório base para todos os outputs
                                     # Parâmetro opcional para explicações locais
                                     ids_talhoes_explicar: Optional[List[str]] = None,
                                     # Nome da coluna de ID dos talhões
                                     id_column_name: Optional[str] = None
                                     ) -> Task:
        """
        Define uma Task para o Cientista de Dados gerar um relatório completo de interpretabilidade
        para um modelo de machine learning treinado, utilizando técnicas como Feature Importance,
        Partial Dependence Plots (PDP) e SHAP.
        """

        # Constrói a descrição da tarefa de forma dinâmica
        description = dedent(f"""
            Sua missão como Cientista de Dados é realizar uma análise de interpretabilidade profunda
            no modelo preditivo localizado em '{modelo_a_interpretar_path}', que foi treinado para prever '{tipo_modelo_interpretar}'.
            Você deve usar o conjunto de dados de '{file_path_dados_para_interpretacao}' para gerar as explicações.
            Todos os artefatos (gráficos, relatório) devem ser salvos em subdiretórios de '{output_folder_interpretacao}'.

            **Passos Detalhados da Análise:**

            1.  **Carregamento do Modelo e Dados:**
                - Utilize suas ferramentas ou escreva código (via 'Code Interpreter Tool') para carregar o modelo serializado de '{modelo_a_interpretar_path}'.
                - Carregue o dataset de interpretação de '{file_path_dados_para_interpretacao}' (use a 'CSV Loader Tool').
                - Identifique a variável alvo e separe as features (X) da variável alvo (y) no dataset, pois bibliotecas como SHAP podem precisar disso.

            2.  **Análise de Importância Global das Features:**
                - Gere um gráfico de barras mostrando as top 15 features mais importantes do modelo. Utilize um método apropriado
                  (ex: `feature_importances_` intrínseco para modelos de árvore, ou Permutation Importance para modelos caixa-preta).
                - Salve este gráfico como PNG no diretório de output.

            3.  **Análise de Efeito Marginal (PDP - Partial Dependence Plots):**
                - Para as 3 a 5 features mais importantes identificadas, gere Partial Dependence Plots (PDPs) para visualizar
                  como a predição do modelo muda marginalmente com a variação de cada uma dessas features.
                - Salve cada gráfico PDP como um arquivo PNG individual.

            4.  **Explicações Locais com SHAP (se o modelo for compatível):**
                - Utilize a biblioteca SHAP para calcular os SHAP values para as instâncias no dataset de interpretação.
                - Gere e salve um SHAP summary plot (ex: beeswarm plot) para uma visão geral do impacto das features.
                {f"- Gere e salve SHAP force plots ou waterfall plots individuais para os seguintes talhões: {ids_talhoes_explicar} (usando a coluna '{id_column_name}' para identificá-los)." if ids_talhoes_explicar and id_column_name else ""}

            5.  **Relatório de Interpretabilidade em Markdown:**
                - Compile todas as análises, gráficos (com referências aos seus caminhos de arquivo) e seus insights
                  agronômicos em um relatório Markdown detalhado e bem estruturado.
                - Utilize a 'Markdown Saver Tool' para salvar o relatório final.

            **Instrução sobre Geração de Código:**
            Para os gráficos de interpretabilidade (PDP, SHAP), você precisará gerar e executar código Python
            usando bibliotecas como `scikit-learn`, `shap`, `matplotlib`, e `seaborn` através da sua 'Code Interpreter Tool'.
            Inclua trechos de código chave no seu relatório final para documentar a metodologia.
        """)

        # O expected_output deve ser um dicionário estruturado que a task final de salvamento (se houvesse) produziria,
        # ou o caminho para o relatório principal se essa for a única saída explícita.
        expected_output = dedent(f"""
            Um dicionário Python estruturado confirmando a conclusão da análise de interpretabilidade.
            O dicionário DEVE incluir as seguintes chaves principais:
            - 'status': "sucesso" ou um tipo de erro.
            - 'message': Mensagem descritiva da operação geral.
            - 'interpretability_report_path' (se sucesso): O caminho completo para o relatório Markdown salvo
              (em um subdiretório de '{output_folder_interpretacao}').
            - 'generated_plots_directory' (se sucesso): O caminho para o diretório onde todos os plots
              (Feature Importance, PDPs, SHAP plots) foram salvos.
            - 'key_findings_summary' (se sucesso): Um resumo textual dos 3 principais insights obtidos da análise.
            
            O conteúdo do relatório Markdown deve ser abrangente, incluindo todas as análises e gráficos solicitados,
            e uma conclusão sobre a plausibilidade agronômica do comportamento do modelo.
        """)

        return Task(
            description=description,
            expected_output=expected_output,
            agent=agent,  # O cientista_dados_agent
            async_execution=False
        )

    def predict_with_model(self,
                           agent: Agent,  # cientista_dados_agent
                           model_pipeline_path: str,
                           new_data_path: str  # Caminho para o CSV com novos dados
                           # O output_predictions_csv_path foi removido daqui,
                           # pois a tool de predição não salva por padrão.
                           # Uma task de salvamento separada seria mais modular.
                           ) -> Task:
        """
        Define uma Task para o Cientista de Dados carregar um modelo PyCaret treinado
        e realizar predições em novos dados.
        """
        return Task(
            description=dedent(f"""
                Sua tarefa é utilizar um modelo PyCaret previamente treinado para gerar predições
                em um novo conjunto de dados.

                **Instruções Detalhadas:**
                1.  Utilize a ferramenta 'PyCaret Model Predictor Tool' para realizar a predição.
                2.  Configure a ferramenta com os seguintes parâmetros:
                    - model_pipeline_path_with_pkl: '{model_pipeline_path}'
                    - new_data_input: '{new_data_path}'
                    - input_data_type: 'path'

                A ferramenta 'PyCaret Model Predictor Tool' cuidará de carregar o modelo, carregar
                os novos dados do CSV, e aplicar o pipeline completo (incluindo pré-processamento)
                para gerar as predições.

                O output desta tarefa DEVE SER o dicionário Python completo retornado pela ferramenta,
                contendo as predições e uma amostra do DataFrame com as predições.
            """),
            expected_output=dedent(f"""
                Um dicionário Python detalhado, conforme retornado pela 'PyCaret Model Predictor Tool'.
                Este dicionário DEVE incluir as seguintes chaves principais:
                - 'status': "sucesso" ou um tipo de erro.
                - 'message': Mensagem descritiva da operação.
                - 'predictions_output' (se sucesso): Uma lista de dicionários, onde cada dicionário
                  contém a predição para um registro (ex: {{'prediction': valor_predito}}).
                - 'predictions_dataframe_sample' (se sucesso): Uma amostra (lista de dicionários)
                  do DataFrame completo que inclui os dados de entrada e a(s) coluna(s) de predição.
                
                Exemplo de output de sucesso:
                {{
                    "status": "sucesso",
                    "message": "Predições realizadas com sucesso.",
                    "predictions_output": [{{'prediction': 120.5}}, {{'prediction': 150.2}}, ...],
                    "predictions_dataframe_sample": [{{'feature1': 'a', 'prediction': 120.5}}, ...]
                }}
            """),
            agent=agent,
            async_execution=False
        )

    # Se você precisar de uma task separada para salvar as predições em CSV:
    # def save_prediction_results(self, agent: Agent, context_prediction_task: Task, output_csv_path: str) -> Task:
    #     return Task(
    #         description=f"Os resultados da predição (uma lista de dicionários) estão no output da tarefa anterior ('{context_prediction_task.description[:50]}...'), na chave 'predictions_output'. Salve esses dados em um arquivo CSV em '{output_csv_path}' usando a 'CSV Saver Tool'.",
    #         expected_output=f"Dicionário da CSV Saver Tool confirmando o salvamento em '{output_csv_path}'.",
    #         agent=agent,
    #         context=[context_prediction_task]
    #     )
