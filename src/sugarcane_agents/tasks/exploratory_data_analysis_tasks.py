from crewai import Task, Agent
from textwrap import dedent
from typing import List, Dict, Any, Optional, Literal

# Não há necessidade de importar as tools aqui diretamente.
# O agente designado já deve possuir as ferramentas.


class ExploratoryDataAnalysisTasks:

    def gerar_estatisticas_descritivas(self,
                                       agent: Agent,
                                       data_file_path: str,
                                       output_csv_path: str
                                       ) -> Task:
        """
        Define uma Task para o agente gerar estatísticas descritivas de um arquivo CSV.
        O agente deve usar sua 'Descriptive Statistics Generator Tool'.
        """
        return Task(
            description=dedent(f"""
                Sua missão é realizar uma análise estatística descritiva completa do conjunto de dados
                localizado em '{data_file_path}'.
                Utilize sua ferramenta 'Descriptive Statistics Generator Tool' com os seguintes parâmetros:
                - file_path: '{data_file_path}'
                - output_csv_path: '{output_csv_path}'
                
                A ferramenta calculará para todas as colunas numéricas: contagem, média, desvio padrão,
                valor mínimo, os percentis (25%, 50%, 75%), valor máximo, variância, assimetria (skewness) 
                e curtose (kurtosis). Também incluirá a contagem de valores ausentes (NaN) para todas as colunas.
                O output desta tarefa DEVE SER o dicionário completo retornado pela ferramenta.
            """),
            expected_output=dedent(f"""
                Um dicionário Python detalhado, conforme retornado pela 'Descriptive Statistics Generator Tool'.
                Este dicionário DEVE incluir as seguintes chaves principais:
                - 'status': String indicando o sucesso ou tipo de erro (ex: "sucesso", "erro_arquivo_nao_encontrado").
                - 'message': String com uma mensagem descritiva.
                - 'output_file_path': String com o caminho completo onde o arquivo CSV 
                                      com as estatísticas descritivas foi salvo (deve ser '{output_csv_path}').
                Exemplo: {{"status": "sucesso", "message": "Estatísticas salvas...", "output_file_path": "{output_csv_path}"}}
            """),
            agent=agent,
            async_execution=False
        )

    def analisar_correlacoes_num(self,
                                 agent: Agent,
                                 data_file_path: str,
                                 output_csv_path: str,  # Ex: "data/relatorios/exploracao_dados/matriz_correlacao.csv"
                                 # Ex: "data/relatorios/exploracao_dados/visualizacoes/correlacao_heatmap.png"
                                 output_img_path: str,
                                 correlation_threshold: float = 0.7  # Limiar para considerar correlação forte
                                 ) -> Task:
        """
        Define uma Task para o agente analisar correlações numéricas entre as variáveis
        de um dataset CSV, gerar um heatmap e identificar pares fortemente correlacionados.
        O agente deve usar sua 'Correlation Analysis Tool'.
        """
        return Task(
            description=dedent(f"""
                Sua missão é realizar uma análise de correlação detalhada das variáveis numéricas
                presentes no conjunto de dados localizado em '{data_file_path}'.

                Utilize sua ferramenta 'Correlation Analysis Tool' com os seguintes parâmetros:
                - input_csv_path: '{data_file_path}'
                - output_csv_path: '{output_csv_path}'
                - output_img_path: '{output_img_path}'
                
                A ferramenta deve executar as seguintes ações:
                1. Calcular a matriz de correlação de Pearson completa entre todas as variáveis numéricas.
                2. Salvar esta matriz de correlação em um arquivo CSV no caminho especificado.
                3. Gerar e salvar um heatmap visual (mapa de calor) da matriz de correlação como uma imagem PNG no caminho especificado.
                
                Além de salvar os arquivos, sua análise deve identificar e listar explicitamente
                quaisquer pares de variáveis que demonstrem uma correlação forte, definida como um valor
                absoluto do coeficiente de correlação maior ou igual a {correlation_threshold}.

                O output desta tarefa DEVE SER o dicionário Python completo retornado pela 
                'Correlation Analysis Tool', que inclui o status da operação, uma mensagem e os caminhos dos arquivos.
            """),
            expected_output=dedent(f"""
                Um dicionário Python estruturado, conforme retornado pela 'Correlation Analysis Tool'.
                Este dicionário DEVE incluir as seguintes chaves principais:
                - 'status': Uma string indicando "sucesso" ou o tipo de erro (ex: "erro_leitura_csv", "aviso_sem_colunas_numericas").
                - 'message': Uma string com uma mensagem descritiva da operação.
                - 'correlation_matrix_csv_path' (OBRIGATÓRIO se status="sucesso"): O caminho completo para o arquivo CSV 
                  contendo a matriz de correlação (deve ser '{output_csv_path}').
                - 'correlation_heatmap_png_path' (OBRIGATÓRIO se status="sucesso"): O caminho completo para a imagem PNG 
                  do heatmap da matriz de correlação (deve ser '{output_img_path}').
                - 'strong_correlations' (Opcional, se a tool gerar e houver): Uma lista de dicionários,
                  onde cada dicionário representa um par de variáveis com correlação forte e seu valor.
                  Ex: [{{"par_variaveis": "VARIAVEL_A vs VARIAVEL_B", "coeficiente_correlacao": 0.85}}, ...]
                
                Exemplo de estrutura de output em caso de SUCESSO:
                {{
                    "status": "sucesso",
                    "message": "Análise de correlação concluída. Matriz CSV e Heatmap PNG salvos.",
                    "correlation_matrix_csv_path": "{output_csv_path}",
                    "correlation_heatmap_png_path": "{output_img_path}",
                    "strong_correlations": [
                        {{"par_variaveis": "TCH vs CHUVA_TOTAL_ANO_MM", "coeficiente_correlacao": 0.75}}
                    ]
                }}
                Se não houver correlações fortes, a lista 'strong_correlations' pode estar vazia ou ausente.
            """),
            agent=agent,
            async_execution=False
        )

    def analisar_distribuicao_variaveis_chave(self,
                                              agent: Agent,
                                              data_file_path: str,
                                              variaveis_chave: List[str],
                                              output_report_path: str,  # Para o CSV/MD com estatísticas e testes
                                              output_plots_dir: str
                                              ) -> Task:
        """
        Define uma Task para analisar a distribuição de variáveis chave.
        O agente deve usar sua 'Data Distribution Analysis Tool'.
        """
        variaveis_str = ", ".join([f"'{v}'" for v in variaveis_chave])
        return Task(
            description=dedent(f"""
                Sua tarefa é analisar a distribuição das seguintes variáveis chave do dataset em '{data_file_path}': {variaveis_str}.
                Utilize sua ferramenta 'Data Distribution Analysis Tool' com os seguintes parâmetros:
                - file_path: '{data_file_path}'
                - columns_to_analyze: {variaveis_chave}
                - output_report_csv_path: '{output_report_path}'
                - output_plots_dir: '{output_plots_dir}'
                
                Para cada variável especificada, a ferramenta deve:
                1. Calcular estatísticas descritivas relevantes (média, mediana, desvio padrão, min, max, quartis, IQR).
                2. Realizar um teste de normalidade (Shapiro-Wilk) e reportar o p-valor e a conclusão (Normal/Não Normal).
                3. Gerar e salvar um histograma com uma estimativa de densidade do kernel (KDE).
                
                A ferramenta salvará um relatório CSV consolidado em '{output_report_path}' e os plots individuais
                no diretório '{output_plots_dir}'.
                O output desta tarefa DEVE SER o dicionário completo retornado pela ferramenta.
            """),
            expected_output=dedent(f"""
                Um dicionário Python detalhado, conforme retornado pela 'Data Distribution Analysis Tool'.
                Este dicionário DEVE incluir as seguintes chaves principais:
                - 'status': String indicando o sucesso ou tipo de erro.
                - 'message': String com uma mensagem descritiva.
                - 'report_csv_path' (se sucesso): Caminho do relatório CSV salvo ('{output_report_path}').
                - 'plots_directory' (se sucesso): Caminho do diretório onde os plots foram salvos ('{output_plots_dir}').
                - 'plots_generated_paths' (se sucesso): Lista de strings com os caminhos completos de cada plot gerado.
                
                Exemplo de output de sucesso:
                {{
                    "status": "sucesso",
                    "message": "Análise de distribuição concluída...",
                    "report_csv_path": "{output_report_path}",
                    "plots_directory": "{output_plots_dir}",
                    "plots_generated_paths": ["{output_plots_dir}/var1_dist.png", ...]
                }}
            """),
            agent=agent,
            async_execution=False
        )

    def analisar_tendencias_temporais_simples(self,
                                              agent: Agent,
                                              data_file_path: str,
                                              date_column: str,
                                              value_columns: List[str],
                                              aggregation_method: Literal['mean', 'sum'],
                                              output_report_path: str,
                                              output_plots_dir: str
                                              ) -> Task:
        """
        Define uma Task para analisar tendências temporais anuais simples.
        O agente deve usar sua 'Simple Annual Time Series Trend Tool'.
        """
        return Task(
            description=dedent(f"""
                    Analise as tendências temporais anuais para as colunas de valor {value_columns}
                    no dataset localizado em '{data_file_path}', usando a coluna '{date_column}' como referência temporal.
                    Utilize sua ferramenta 'Simple Annual Time Series Trend Tool' com os seguintes parâmetros:
                    - file_path: '{data_file_path}'
                    - date_column: '{date_column}'
                    - value_columns: {value_columns}
                    - aggregation_method: '{aggregation_method}'
                    - output_report_csv_path: '{output_report_path}'
                    - output_plots_dir: '{output_plots_dir}'
    
                    A ferramenta agregará os dados, calculará tendências lineares e gerará plots e um relatório CSV.
                    O output desta tarefa DEVE SER o dicionário completo retornado pela ferramenta.
                """),
            expected_output=dedent(f"""
                    Um dicionário Python detalhado, conforme retornado pela 'Simple Annual Time Series Trend Tool'.
                    Este dicionário DEVE incluir as seguintes chaves principais:
                    - 'status': Uma string indicando "sucesso" ou o tipo de erro.
                    - 'message': Uma string com uma mensagem descritiva.
                    - 'report_csv_path' (se sucesso): O caminho do relatório CSV salvo (deve ser '{output_report_path}').
                    - 'plots_directory' (se sucesso): O caminho do diretório onde os plots de tendência foram salvos (deve ser '{output_plots_dir}').
                    - 'plots_generated_details' (se sucesso): Uma lista de dicionários com detalhes de cada plot gerado.
                    
                    Exemplo de output de sucesso:
                    {{
                        "status": "sucesso",
                        "message": "Análise de tendência temporal concluída...",
                        "report_csv_path": "{output_report_path}",
                        "plots_directory": "{output_plots_dir}",
                        "plots_generated_details": [{{"coluna_analisada": "TCH", "caminho_plot": "{output_plots_dir}/tch_tendencia_anual_mean.png"}}, ...]
                    }}
                """),
            agent=agent,
            async_execution=False
        )

    def gerar_visualizacoes_exploratorias(self,
                                          agent: Agent,
                                          data_file_path: str,
                                          plot_specs: List[Dict[str, Any]],
                                          output_base_dir: str
                                          ) -> Task:
        """
        Define uma Task para gerar visualizações exploratórias customizadas.
        O agente deve usar sua 'Agricultural Data Plotting Tool'.
        """
        plot_descriptions_str_list = []
        if plot_specs:
            for spec_idx, spec in enumerate(plot_specs):
                plot_type = spec.get('plot_type', 'Desconhecido')
                x_cols = spec.get('x_columns', 'N/A')
                y_col = spec.get('y_column', 'N/A')
                hue_col = spec.get('hue_column', 'N/A')
                plot_descriptions_str_list.append(
                    f"  {spec_idx+1}. Tipo: {plot_type}, Coluna(s) X: {x_cols}, Coluna Y: {y_col}, Hue: {hue_col}"
                )
        plot_descriptions_for_task = "\n".join(
            plot_descriptions_str_list) if plot_descriptions_str_list else "Nenhuma especificação de plot detalhada fornecida."

        return Task(
            description=dedent(f"""
                Sua tarefa é gerar um conjunto de visualizações gráficas para Análise Exploratória de Dados (EDA)
                a partir do arquivo CSV localizado em '{data_file_path}'.
                Utilize sua ferramenta 'Agricultural Data Plotting Tool' com os seguintes parâmetros:
                - data_input_path: '{data_file_path}'
                - output_folder: '{output_base_dir}'
                - E as especificações de plot (plot_type, y_column, x_columns, hue_column) conforme detalhado abaixo:
                
                Especificações dos Gráficos a serem gerados:
{plot_descriptions_for_task}
                
                O output desta tarefa DEVE SER o dicionário completo retornado pela ferramenta.
            """),
            expected_output=dedent(f"""
                Um dicionário Python detalhado, conforme retornado pela 'Agricultural Data Plotting Tool'.
                Este dicionário DEVE incluir:
                - 'status': String indicando o sucesso, aviso ou tipo de erro.
                - 'message': String com uma mensagem descritiva.
                - 'plots_gerados_info' (se status="sucesso" ou "aviso_..."): Uma lista de dicionários, onde cada 
                  dicionário contém 'tipo_plot', 'descricao_plot', e 'caminho_arquivo' para cada plot gerado.
            """),
            agent=agent,
            async_execution=False
        )

    # <<< MÉTODO DA TASK DE ANÁLISE BIVARIADA INTEGRADO AQUI >>>
    def analisar_relacao_com_alvo(self,
                                  agent: Agent,
                                  file_path_dataset: str,
                                  output_folder_plots: str,
                                  output_report_markdown_path: str,
                                  target_variable: str,
                                  continuous_predictor_vars: Optional[List[str]] = None,
                                  categorical_predictor_vars: Optional[List[str]] = None
                                  ) -> Task:
        """
        Define uma Task para o agente analisar a relação bivariada entre uma variável alvo
        e um conjunto de preditores contínuos (via scatter plots) e categóricos (via boxplots),
        gerando plots e um relatório interpretativo em Markdown.
        """
        if continuous_predictor_vars is None:
            continuous_predictor_vars = [
                'SOMA_PRECIPITACAO_CICLO_mm', 'MEDIA_TEMP_MEDIA_CICLO_C']
        if categorical_predictor_vars is None:
            categorical_predictor_vars = ['CD_VARIEDADE', 'NR_CORTE']

        continuous_analysis_desc_items = [
            f"  - '{col_cont}' vs. '{target_variable}' (gere um scatter plot)." for col_cont in continuous_predictor_vars
        ] if continuous_predictor_vars else ["  - Nenhuma variável contínua para scatter plot."]
        continuous_analysis_desc_str = "\n".join(
            continuous_analysis_desc_items)

        categorical_analysis_desc_items = [
            f"  - '{target_variable}' por '{col_cat}' (gere um boxplot)." for col_cat in categorical_predictor_vars
        ] if categorical_predictor_vars else ["  - Nenhuma variável categórica para boxplot."]
        categorical_analysis_desc_str = "\n".join(
            categorical_analysis_desc_items)

        description = dedent(f"""
            Sua missão é realizar uma análise bivariada detalhada para investigar a relação entre a variável 
            alvo '{target_variable}' e variáveis preditoras selecionadas do dataset em '{file_path_dataset}'.

            **Passos Detalhados da Análise:**
            1.  **Carregamento dos Dados:** A 'Agricultural Data Plotting Tool' que você usará para os gráficos já
                carrega o arquivo CSV de '{file_path_dataset}' internamente. Passe este caminho para ela.

            2.  **Análise Gráfica com Preditores Contínuos:**
{continuous_analysis_desc_str}
                Para cada um, use a 'Agricultural Data Plotting Tool' com `plot_type='scatter'`, 
                `y_column='{target_variable}'`, e a respectiva variável contínua como `x_columns` (uma lista com um item).
                Analise a tendência, dispersão e correlação visual.

            3.  **Análise Gráfica com Preditores Categóricos:**
{categorical_analysis_desc_str}
                Para cada um, use a 'Agricultural Data Plotting Tool' com `plot_type='boxplot'`,
                `y_column='{target_variable}'`, e a respectiva variável categórica como `x_columns` (uma lista com um item).
                Compare distribuições e medianas.
            
            **Diretrizes para Plotagem:**
            - Todos os gráficos devem ter títulos claros e eixos nomeados.
            - Salve todos os gráficos como PNGs no diretório '{output_folder_plots}'.
            - Colete os caminhos de todos os plots gerados (a 'Agricultural Data Plotting Tool' retorna isso).

            4.  **Relatório Consolidado em Markdown:**
                Prepare um relatório Markdown ({output_report_markdown_path}) com suas observações para CADA relação.
                Inclua o nome do arquivo de cada plot. Use a 'Markdown Saver Tool' para salvar.

            O output final desta tarefa DEVE SER um dicionário Python estruturado detalhando os resultados.
        """)

        return Task(
            description=description,
            expected_output=dedent(f"""
                Um dicionário Python estruturado confirmando a conclusão da análise bivariada e do relatório.
                DEVE incluir: 'status', 'message', 'report_markdown_path' ('{output_report_markdown_path}'),
                'plot_output_directory_used' ('{output_folder_plots}'), e 'generated_plots_details'
                (lista de dicts com 'tipo_plot', 'descricao_plot', 'caminho_arquivo' para cada plot).
            """),
            agent=agent,
            async_execution=False
        )

    def analisar_distribuicao_visual_com_interpretacao(self,  # Nome sugerido para o método
                                                       agent: Agent,
                                                       file_path_dataset: str,
                                                       output_folder_dist_plots: str,
                                                       output_report_markdown_path: str,
                                                       lista_variaveis_analise: Optional[List[str]] = None
                                                       ) -> Task:
        """
        Define uma Task para o agente realizar uma análise visual e descritiva da distribuição
        de variáveis numéricas chave, gerando histogramas, boxplots e um relatório interpretativo.
        """

        # Lógica para construir a instrução sobre quais variáveis analisar
        variaveis_info_desc = ""
        if lista_variaveis_analise:
            variaveis_str = ", ".join(
                [f"'{v}'" for v in lista_variaveis_analise])
            variaveis_info_desc = f"Concentre sua análise nas seguintes variáveis especificadas: {variaveis_str}."
        else:
            variaveis_info_desc = (
                "Você deve primeiro identificar as colunas numéricas mais relevantes para análise de distribuição. "
                "Para isso, consulte o dicionário de dados em 'docs/book_dados.md' usando sua 'Smart MD Reader Tool' "
                "para entender o significado das colunas. Priorize variáveis como 'PRODUTIVIDADE_REALIZADA_TCH', "
                "'ATR_REALIZADO', 'SOMA_PRECIPITACAO_CICLO_mm', 'MEDIA_TEMP_MEDIA_CICLO_C', etc. "
                "Exclua colunas que sejam apenas identificadores ou códigos."
            )

        description = dedent(f"""
            Sua missão é realizar uma análise visual e interpretativa da distribuição de variáveis numéricas chave
            do conjunto de dados localizado em '{file_path_dataset}'.

            **Passos Detalhados da Análise:**

            1.  **Seleção/Confirmação de Variáveis para Análise:**
                {variaveis_info_desc}
                Se a lista de variáveis não foi fornecida explicitamente, selecione um conjunto apropriado de
                variáveis numéricas para esta análise de distribuição.

            2.  **Carregamento dos Dados (se necessário pela ferramenta de plotagem):**
                Antes de gerar os gráficos, garanta que os dados de '{file_path_dataset}' estejam carregados.
                Se a sua 'Agricultural Data Plotting Tool' não carregar arquivos CSV diretamente, utilize sua
                'CSV Loader Tool' (com sep=';' e encoding apropriado, ex: 'latin1' ou 'utf-8') para carregar os dados.
                O output da 'CSV Loader Tool' (um dicionário com 'data_sample' ou dados completos)
                será o input de dados para a 'Agricultural Data Plotting Tool'.

            3.  **Geração de Gráficos de Distribuição (para cada variável numérica selecionada):**
                a.  **Histograma com KDE:** Utilize a 'Agricultural Data Plotting Tool' com `plot_type='histogram'`
                    para gerar um histograma e uma curva de Estimativa de Densidade do Kernel (KDE). Isso ajudará
                    a visualizar a forma da distribuição.
                b.  **Boxplot Univariado:** Utilize a 'Agricultural Data Plotting Tool' com `plot_type='boxplot'`
                    para gerar um boxplot. Para um boxplot univariado com esta ferramenta, você deve especificar
                    a variável numérica como `y_column` e pode omitir `x_columns` ou usar uma coluna categórica
                    dummy com um único valor se a ferramenta exigir um `x`. (Verifique a documentação da sua tool).

            4.  **Salvamento dos Gráficos:**
                Salve todos os gráficos gerados como arquivos PNG individuais na pasta '{output_folder_dist_plots}'.
                A 'Agricultural Data Plotting Tool' deve ser instruída a usar nomes de arquivo descritivos
                (ex: histograma_NOME_VARIAVEL.png, boxplot_NOME_VARIAVEL.png).
                Colete os caminhos completos de todos os arquivos de plot gerados.

            5.  **Relatório Descritivo e Interpretativo em Markdown:**
                Após gerar todas as visualizações, prepare um relatório conciso em Markdown.
                Para CADA variável numérica analisada, o relatório deve incluir:
                a.  O nome da variável.
                b.  Uma breve descrição da forma da sua distribuição (ex: simétrica, assimétrica à direita/esquerda, multimodal).
                c.  Observações sobre a dispersão dos dados (ex: concentrada, espalhada).
                d.  Identificação e discussão sobre a presença e características de outliers (baseado principalmente no boxplot).
                e.  O nome do arquivo de imagem do histograma/KDE e do boxplot correspondentes.
                Utilize a 'Markdown Saver Tool' para salvar este relatório completo no caminho '{output_report_markdown_path}'.

            O output final desta tarefa DEVE SER um dicionário Python estruturado detalhando os resultados.
        """)

        return Task(
            description=description,
            expected_output=dedent(f"""
                Um dicionário Python estruturado confirmando a conclusão da análise visual de distribuição e da geração do relatório.
                Este dicionário DEVE incluir as seguintes chaves principais:
                - 'status': Uma string indicando o sucesso ou o tipo de erro (ex: "sucesso", "erro_leitura_csv", "erro_plotagem").
                - 'message': Uma string com uma mensagem descritiva da operação geral.
                - 'report_markdown_path' (OBRIGATÓRIO se status="sucesso"): O caminho completo para o relatório Markdown salvo 
                  (deve ser '{output_report_markdown_path}').
                - 'plot_output_directory_used' (OBRIGATÓRIO se status="sucesso"): O diretório onde todos os plots foram salvos 
                  (deve ser '{output_folder_dist_plots}').
                - 'generated_plots_details' (OBRIGATÓRIO se status="sucesso" e plots foram gerados): Uma lista de dicionários, 
                  onde cada dicionário contém informações sobre um plot gerado (ex: 'tipo_plot', 'variavel_analisada', 'caminho_arquivo').
                
                Exemplo de estrutura de output em caso de SUCESSO:
                {{
                    "status": "sucesso",
                    "message": "Análise visual de distribuição e geração de relatório concluídas. X plots gerados e relatório salvo.",
                    "report_markdown_path": "{output_report_markdown_path}",
                    "plot_output_directory_used": "{output_folder_dist_plots}",
                    "generated_plots_details": [
                        {{"tipo_plot": "histogram", "variavel_analisada": "TCH", "caminho_arquivo": "{output_folder_dist_plots}/histograma_tch.png"}},
                        {{"tipo_plot": "boxplot", "variavel_analisada": "TCH", "caminho_arquivo": "{output_folder_dist_plots}/boxplot_tch.png"}},
                        // ... mais plots ...
                    ]
                }}
            """),
            agent=agent,  # O analista_dados_agent
            async_execution=False
            # O agente já deve ter as tools: csv_loader_tool (se a plotting_tool não carregar),
            # agricultural_plotting_tool, smart_md_reader (se lista_variaveis_analise for None), markdown_saver_tool.
        )

    def analisar_estatisticas_e_correlacoes_chave(self,  # Nome sugerido para o método
                                                  agent: Agent,
                                                  file_path_dataset: str,
                                                  variaveis_chave: List[str],
                                                  output_report_markdown_path: str,
                                                  output_stats_csv_path: str,  # Path específico para o CSV de estatísticas
                                                  output_corr_csv_path: str,  # Path para o CSV da matriz de correlação
                                                  output_corr_img_path: str,  # Path para a imagem do heatmap
                                                  correlation_threshold: float = 0.6,  # Limiar pode ser um parâmetro
                                                  file_path_book_dados: str = "docs/book_dados.md"
                                                  ) -> Task:
        """
        Define uma Task para o agente realizar uma análise combinada de estatísticas
        descritivas e correlações para um conjunto específico de variáveis chave.
        A task inclui a capacidade de calcular a variável TAH (Toneladas de Açúcar por Hectare)
        se as variáveis base (TCH e ATR) estiverem presentes na lista.
        """

        # Lógica para determinar se o TAH precisa ser calculado e para preparar a descrição
        tah_nome_calculado = "TAH_CALCULADO"
        tch_col_encontrada = next(
            (vc for vc in variaveis_chave if "TCH" in vc.upper()), None)
        atr_col_encontrada = next(
            (vc for vc in variaveis_chave if "ATR" in vc.upper()), None)
        tah_solicitado = any("TAH" in vc.upper() for vc in variaveis_chave)

        instrucao_calculo_tah = ""
        # Cria uma cópia para modificar
        variaveis_finais_analise = list(variaveis_chave)

        if tah_solicitado:
            if tch_col_encontrada and atr_col_encontrada:
                # Remove TAH da lista (se existir) e adiciona o nome calculado para garantir consistência
                variaveis_finais_analise = [
                    vc for vc in variaveis_finais_analise if "TAH" not in vc.upper()]
                if tah_nome_calculado not in variaveis_finais_analise:
                    variaveis_finais_analise.append(tah_nome_calculado)

                instrucao_calculo_tah = dedent(f"""
                - **Cálculo Prévio de TAH:** Antes de prosseguir, você DEVE calcular a variável '{tah_nome_calculado}' 
                  usando a fórmula `({tch_col_encontrada} * {atr_col_encontrada}) / 1000`. Adicione esta nova coluna 
                  ao seu DataFrame em memória. Todas as análises subsequentes devem incluir esta nova variável calculada.
                  (Nota: Você precisará carregar os dados, fazer o cálculo e então passar o DataFrame modificado 
                  para as ferramentas de estatística e correlação. A 'Advanced CSV Tool' pode ser útil para carregar 
                  inicialmente, mas os cálculos precisam ser feitos pelo agente ou por uma ferramenta que execute código Python).
                """)
            else:
                instrucao_calculo_tah = dedent(f"""
                - **Aviso sobre TAH:** A análise para 'TAH' foi solicitada, mas as colunas base 
                  (contendo 'TCH' e 'ATR') não foram encontradas na lista de 'variaveis_chave' fornecida. 
                  A análise para TAH dependerá de sua existência prévia no dataset.
                """)

        variaveis_finais_str = ', '.join(
            f"'{v}'" for v in variaveis_finais_analise)

        description = dedent(f"""
            Sua missão é realizar uma análise focada em estatísticas e correlações para um conjunto 
            específico de variáveis chave do setor sucroenergético, a partir do dataset em '{file_path_dataset}'.

            **Passos Detalhados da Análise:**

            1.  **Consulta ao Dicionário de Dados:** Inicie consultando o arquivo '{file_path_book_dados}'
                usando a 'Smart MD Reader Tool' para entender as definições, unidades e observações 
                sobre as variáveis chave que você analisará: {variaveis_finais_str}.

            2.  **Carregamento e Preparação dos Dados:**
                - Utilize a 'CSV Loader Tool' para carregar o dataset de '{file_path_dataset}'.
                {instrucao_calculo_tah}

            3.  **Cálculo de Estatísticas Descritivas:**
                - Utilize a 'Descriptive Statistics Generator Tool' para calcular estatísticas descritivas
                  detalhadas para TODAS as variáveis em {variaveis_finais_str}.
                - Salve o resultado desta análise em um arquivo CSV no caminho '{output_stats_csv_path}'.

            4.  **Cálculo da Matriz de Correlação:**
                - Utilize a 'Correlation Analysis Tool' para calcular a matriz de correlação de Pearson
                  APENAS entre as variáveis em {variaveis_finais_str}.
                - Salve a matriz de correlação em um arquivo CSV em '{output_corr_csv_path}'.
                - Gere e salve o heatmap da correlação em um arquivo de imagem PNG em '{output_corr_img_path}'.

            5.  **Relatório Final em Markdown:**
                - Consolide todos os resultados em um relatório Markdown, salvo em '{output_report_markdown_path}'
                  usando a 'Markdown Saver Tool'.
                - O relatório deve conter:
                  a. Uma tabela formatada com as estatísticas descritivas das variáveis chave.
                  b. Uma tabela formatada com a matriz de correlação.
                  c. Breves comentários sobre as correlações mais significativas (absoluto >= {correlation_threshold}).
                  d. Referências aos caminhos dos arquivos CSV e do heatmap gerados.

            O output final desta tarefa deve ser um dicionário consolidando os caminhos de todos os artefatos gerados.
        """)

        return Task(
            description=description,
            expected_output=dedent(f"""
                Um dicionário Python estruturado confirmando a conclusão da análise e da geração do relatório,
                e fornecendo os caminhos para todos os artefatos gerados. O dicionário DEVE incluir:
                - 'status': "sucesso" ou um tipo de erro.
                - 'message': Mensagem descritiva da operação geral.
                - 'report_markdown_path' (se sucesso): Caminho completo para o relatório Markdown salvo ('{output_report_markdown_path}').
                - 'statistics_csv_path' (se sucesso): Caminho completo para o CSV de estatísticas ('{output_stats_csv_path}').
                - 'correlation_csv_path' (se sucesso): Caminho completo para o CSV da matriz de correlação ('{output_corr_csv_path}').
                - 'correlation_heatmap_path' (se sucesso): Caminho completo para a imagem do heatmap ('{output_corr_img_path}').
                
                Exemplo de output de sucesso:
                {{
                    "status": "sucesso",
                    "message": "Análise de estatísticas e correlações para variáveis chave concluída.",
                    "report_markdown_path": "{output_report_markdown_path}",
                    "statistics_csv_path": "{output_stats_csv_path}",
                    "correlation_csv_path": "{output_corr_csv_path}",
                    "correlation_heatmap_path": "{output_corr_img_path}"
                }}
            """),
            agent=agent,
            async_execution=False
        )

    def listar_valores_unicos_de_coluna(self,  # Nome do método
                                        agent: Agent,  # analista_dados_agent
                                        file_path_dataset: str,
                                        nome_coluna_analise: str,
                                        # Parâmetros opcionais para a tool, se precisar passar
                                        max_unique_to_list: int = 50
                                        ) -> Task:
        """
        Define uma Task para o agente listar os valores únicos de uma coluna específica
        em um arquivo CSV, utilizando a 'Advanced CSV Data Tool'.
        """

        description = dedent(f"""
            Sua tarefa é identificar e listar todos os valores únicos presentes na coluna
            '{nome_coluna_analise}' do arquivo CSV localizado em '{file_path_dataset}'.

            **Passos Detalhados:**
            1.  Utilize sua ferramenta 'Advanced CSV Data Tool' com a operação 'get_unique_values'.
            2.  Configure a ferramenta com os seguintes parâmetros:
                - file_path: '{file_path_dataset}'
                - operation: 'get_unique_values'
                - column_name: '{nome_coluna_analise}'
            3.  A ferramenta retornará um dicionário contendo o status e uma lista dos valores únicos ('unique_values_list').
            4.  Com base na lista retornada pela ferramenta, formate o resultado final como um texto em Markdown,
                listando cada valor único em uma nova linha, conforme especificado no `expected_output`.
        """)

        return Task(
            description=description,
            expected_output=dedent(f"""
                Um relatório textual em formato Markdown que lista todos os valores únicos encontrados
                na coluna '{nome_coluna_analise}' do arquivo '{file_path_dataset}'.
                O output DEVE seguir estritamente o seguinte formato:

                **Valores Únicos para a Coluna '{nome_coluna_analise}':**

                - [Valor Único 1]
                - [Valor Único 2]
                - [Valor Único 3]
                - ...

                **(Total de X valores únicos encontrados)**
            """),
            agent=agent,
            async_execution=False
        )
