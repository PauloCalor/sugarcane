from crewai import Task, Agent  # Agent importado para type hinting
from textwrap import dedent
# Adicionado Union e Any onde necessário
from typing import Optional, List, Dict, Any, Union
import pandas as pd  # Importado aqui para type hinting, mas a tool é que usará
# diretamente o pandas.
from pathlib import Path  # Necessário para manipulação de caminhos de arquivos

# Não há imports diretos de tools aqui, pois as tools são acessadas através do Agente.
# O Agente passado para cada método de task já deve estar configurado com as tools necessárias.


class MarketAnalysisTasks:

    def simular_dados_de_mercado(self,
                                 agent: Agent,  # Agente com MarketDataSimulatorTool
                                 num_dias_historico: int = 365
                                 ) -> Task:
        """
        Define uma Task para o agente simular dados de mercado (preços e notícias)
        para Açúcar e Etanol. O agente deve usar sua 'Market Data Simulator Tool'.
        """
        return Task(
            description=dedent(f"""
                Sua missão é gerar um conjunto de dados sintético de mercado para as commodities Açúcar e Etanol.
                Utilize a ferramenta 'Market Data Simulator Tool' que você possui.
                Configure a simulação para gerar dados para um período histórico de {num_dias_historico} dias.
                
                O output desta tarefa DEVE SER o dicionário Python completo retornado pela ferramenta,
                que conterá o status da simulação e dois DataFrames (convertidos para lista de dicionários pela ferramenta):
                um para preços ('df_precos_simulados') e outro para notícias ('df_noticias_simuladas').
            """),
            expected_output=dedent(f"""
                Um dicionário Python detalhado, conforme retornado pela 'Market Data Simulator Tool'.
                Este dicionário DEVE incluir as seguintes chaves principais:
                - 'status': "sucesso" ou um tipo de erro (ex: "erro_simulacao").
                - 'message': Mensagem descritiva da operação.
                - 'df_precos_simulados' (OBRIGATÓRIO se status="sucesso"): Uma lista de dicionários, onde cada
                  dicionário representa um registro de preço simulado (com colunas como 'data', 'commodity', 
                  'preco_nacional', 'preco_internacional', 'volume_negociado_dia', etc.).
                - 'df_noticias_simuladas' (OBRIGATÓRIO se status="sucesso"): Uma lista de dicionários, onde cada
                  dicionário representa uma notícia simulada (com colunas como 'data', 'commodity', 
                  'noticia', 'impacto_potencial').
                
                Exemplo de output de sucesso:
                {{
                    "status": "sucesso",
                    "message": "Simulação de dados de mercado concluída. X registros de preços e Y notícias geradas.",
                    "df_precos_simulados": [{{'data': '2023-01-01', 'commodity': 'Açúcar', ...}}, ...],
                    "df_noticias_simuladas": [{{'data': '2023-01-05', 'commodity': 'Etanol', ...}}, ...]
                }}
            """),
            agent=agent
        )

    def realizar_analise_de_mercado(self,
                                    agent: Agent,  # Agente com MarketAnalysisTool e possivelmente CSVLoaderTool
                                    dias_para_projecao: int = 30,
                                    # Task que proveu os dados (simulação)
                                    context_tasks: Optional[List[Task]] = None,
                                    # Parâmetros se os dados NÃO VIEREM da simulação (via contexto)
                                    input_precos_path_ou_dados: Optional[Union[str,
                                                                               List[Dict[str, Any]]]] = None,
                                    input_noticias_path_ou_dados: Optional[Union[str,
                                                                                 List[Dict[str, Any]]]] = None
                                    ) -> Task:
        """
        Define uma Task para o agente realizar uma análise completa de mercado.
        O agente deve usar sua 'Market Analysis Tool'.
        Os dados de preços e notícias podem vir do contexto de uma task de simulação anterior
        OU serem fornecidos como caminhos de arquivo CSV OU como listas de dicionários diretamente.
        """

        # Constrói a instrução sobre a fonte dos dados para a descrição da task
        data_source_instruction = ""
        if context_tasks and context_tasks[0]:
            data_source_instruction = dedent(f"""
                Os dados de mercado (preços e notícias) a serem analisados foram gerados pela tarefa anterior
                (output da task '{context_tasks[0].description[:50].strip().replace(chr(10), ' ')}...').
                Este output é um dicionário. Você DEVE extrair os dados de preços da chave 'df_precos_simulados'
                e os dados de notícias da chave 'df_noticias_simuladas' (ambos são listas de dicionários)
                e passá-los como os argumentos 'df_precos_data' e 'df_noticias_data' respectivamente para a 
                'Market Analysis Tool'.
            """)
        elif isinstance(input_precos_path_ou_dados, str):  # Se um path para preços foi dado
            noticias_info = f"e opcionalmente os dados de notícias do arquivo em '{input_noticias_path_ou_dados}'" if isinstance(
                input_noticias_path_ou_dados, str) else "(sem arquivo de notícias adicional fornecido)"
            data_source_instruction = dedent(f"""
                Os dados de mercado a serem analisados devem ser carregados de arquivos.
                - Dados de Preços: Carregue do arquivo CSV '{input_precos_path_ou_dados}'.
                - Dados de Notícias: {noticias_info}.
                Se a 'Market Analysis Tool' não carrega CSVs diretamente, você deve PRIMEIRO usar sua 'CSV Loader Tool' 
                para carregar o(s) arquivo(s) (use sep=';', encoding='latin1') e então passar os dados carregados 
                (como lista de dicionários da chave 'data_sample' ou dados completos do output do loader) 
                para os argumentos 'df_precos_data' e 'df_noticias_data' da 'Market Analysis Tool'.
            """)
        elif isinstance(input_precos_path_ou_dados, (list, dict)):  # Se os dados de preços foram passados diretamente
            noticias_info_direta = "e os dados de notícias fornecidos diretamente" if input_noticias_path_ou_dados is not None else "(sem dados de notícias diretos fornecidos)"
            data_source_instruction = dedent(f"""
                Utilize os dados de preços fornecidos diretamente {noticias_info_direta} como input
                para os argumentos 'df_precos_data' e 'df_noticias_data' da 'Market Analysis Tool'.
                Os dados já estão em formato de lista de dicionários ou dicionário.
            """)
        else:
            data_source_instruction = "ERRO DE CONFIGURAÇÃO DO FLOW: Fonte de dados de mercado (preços) não especificada."

        return Task(
            description=dedent(f"""
                Sua responsabilidade é realizar uma análise de mercado detalhada para as commodities Açúcar e Etanol.
                {data_source_instruction}
                
                Uma vez que você tenha os dados de preços (e notícias, se disponíveis) prontos para a 
                'Market Analysis Tool' (como List[Dict] ou pd.DataFrame), configure a ferramenta para 
                gerar projeções para os próximos {dias_para_projecao} dias.
                A análise deve cobrir:
                1. Estatísticas descritivas dos preços.
                2. Análise de tendência (ex: usando médias móveis).
                3. Análise de padrões de sazonalidade.
                4. Correlação entre preços nacionais e internacionais (se aplicável).
                5. Impacto potencial de notícias (se dados de notícias fornecidos).
                6. Projeções de preços.
                
                O output desta tarefa DEVE SER o dicionário Python completo retornado pela 'Market Analysis Tool'.
            """),
            agent=agent,
            context=context_tasks if context_tasks else [],
            expected_output=dedent(f"""
                Um dicionário Python detalhado, conforme retornado pela 'Market Analysis Tool'.
                Este dicionário DEVE incluir uma chave 'status' ("sucesso" ou tipo de erro) e 'message'.
                Se sucesso, deve incluir uma chave principal 'resultados', que por sua vez contém
                uma sub-chave 'analises_por_commodity'. Dentro desta, haverá dicionários para 'Açúcar' e 'Etanol',
                cada um com seções para: 'estatisticas_descritivas', 'analise_tendencia_mm', 
                'analise_sazonalidade_media_mensal', 'correlacao_preco_internacional', 
                'resumo_impacto_noticias_recentes', e 'projecao_precos_linear_simples' 
                (contendo 'datas_projetadas' e 'precos_projetados').
                
                Exemplo (sucesso, estrutura parcial):
                {{
                    "status": "sucesso",
                    "message": "Análise de mercado concluída.",
                    "resultados": {{
                        "analises_por_commodity": {{
                            "Açúcar": {{
                                "estatisticas_descritivas": {{"preco_nacional_atual": ..., ...}},
                                "projecao_precos_linear_simples": {{"datas_projetadas": ["2024-06-05", ...], "precos_projetados": [22.50, ...]}}
                                ...
                            }},
                            "Etanol": {{...}}
                        }}
                    }}
                }}
            """)
        )

    def gerar_visualizacoes_de_mercado(self,
                                       agent: Agent,  # Agente com MarketPlottingTool
                                       output_dir_plots: str,
                                       # [task_dados_mercado, task_analise_mercado]
                                       context_tasks: List[Task],
                                       # Parâmetro para o path dos dados de PREÇOS se não vierem da simulação
                                       input_precos_path_ou_dados_para_plot: Optional[
                                           Union[str, List[Dict[str, Any]]]] = None,
                                       # Lista como ["evolucao", "sazonalidade", ...]
                                       plots_a_gerar: Optional[List[str]] = None
                                       ) -> Task:
        """
        Define uma Task para gerar visualizações dos dados e análises de mercado.
        O agente deve usar sua 'Market Data Plotting Tool'.
        """
        plots_solicitados_str = "todos os plots padrão (evolução, sazonalidade, correlação, projeção, volatilidade)"
        if plots_a_gerar:
            plots_solicitados_str = f"os seguintes plots: {', '.join(plots_a_gerar)}"

        # Instrução sobre como obter df_precos_data para a tool de plotagem
        precos_data_source_instruction = ""
        # A primeira task no contexto (context_tasks[0]) é a que forneceu os dados de mercado (simulados ou paths)
        # Se veio da simulação
        if context_tasks and context_tasks[0] and "simular_dados_de_mercado" in context_tasks[0].description.lower():
            precos_data_source_instruction = "Os dados de preços brutos ('df_precos_data') para a ferramenta de plotagem devem ser extraídos da chave 'df_precos_simulados' do output da primeira task no contexto (simulação)."
        elif input_precos_path_ou_dados_para_plot:
            if isinstance(input_precos_path_ou_dados_para_plot, str):
                precos_data_source_instruction = f"Os dados de preços brutos ('df_precos_data') para a ferramenta de plotagem devem ser carregados do arquivo CSV '{input_precos_path_ou_dados_para_plot}' (use 'CSV Loader Tool' se a 'Market Plotting Tool' não carregar CSVs)."
            else:  # Assumindo List[Dict]
                precos_data_source_instruction = "Os dados de preços brutos ('df_precos_data') para a ferramenta de plotagem foram fornecidos diretamente como input para esta task (use-os)."
        else:
            precos_data_source_instruction = "ERRO DE CONFIGURAÇÃO: Fonte dos dados de preços para plotagem não especificada."

        return Task(
            description=dedent(f"""
                Sua missão é gerar visualizações gráficas que ilustrem os dados e as análises de mercado.
                {precos_data_source_instruction}
                Os resultados da análise de mercado detalhada (necessários para os plots de sazonalidade e projeção) 
                estão disponíveis no output da segunda task no contexto (tarefa '{context_tasks[1].description[:50].strip().replace(chr(10), ' ')}...'), 
                provavelmente na chave 'resultados'. Extraia esses resultados para o parâmetro 'resultados_analise_mercado' da ferramenta de plotagem.
                
                Utilize a ferramenta 'Market Data Plotting Tool'.
                Configure a ferramenta para salvar todos os plots no diretório: '{output_dir_plots}'.
                Você deve gerar {plots_solicitados_str}.
                
                O output desta tarefa DEVE SER o dicionário Python completo retornado pela 'Market Data Plotting Tool'.
            """),
            agent=agent,
            context=context_tasks,
            expected_output=dedent(f"""
                Um dicionário Python detalhado, conforme retornado pela 'Market Data Plotting Tool'.
                Este dicionário DEVE incluir:
                - 'status': "sucesso" ou tipo de erro/aviso.
                - 'message': Mensagem descritiva.
                - 'plots_gerados_info' (se status="sucesso" ou "aviso_..."): Uma lista de dicionários, onde cada 
                  dicionário contém 'tipo_plot', 'descricao_plot', e 'caminho_arquivo' para cada plot gerado.
                  Todos os caminhos devem ser para arquivos dentro de '{output_dir_plots}'.
                
                Exemplo (sucesso):
                {{
                    "status": "sucesso",
                    "message": "Geração de visualizações concluída...",
                    "plots_gerados_info": [
                        {{"tipo_plot": "evolucao", "descricao": "Evolução dos Preços...", "caminho_arquivo": "{output_dir_plots}/evolucao_precos.png"}},
                        ...
                    ]
                }}
            """)
        )

    def interpretar_analise_mercado_e_recomendar(self,
                                                 agent: Agent,  # economist_agent
                                                 # [task_analise, task_visualizacoes]
                                                 context_tasks: List[Task],
                                                 pergunta_chave_estrategica: str  # Passada pelo Flow
                                                 ) -> Task:
        """
        Define uma Task para o agente economista interpretar as análises e gerar recomendações.
        """
        return Task(
            description=dedent(f"""
                Você é o Analista Econômico Especialista no Setor Sucroenergético.
                Com base nos resultados da análise de dados de mercado (disponível no output da primeira task no contexto, chave 'resultados')
                e nas informações sobre as visualizações geradas (disponível no output da segunda task no contexto, chave 'plots_gerados_info'),
                sua tarefa é interpretar profundamente todos esses dados (estatísticas, tendências, sazonalidade,
                impacto de notícias, correlações, projeções de preços e gráficos) para responder à seguinte pergunta chave:

                "{pergunta_chave_estrategica}"

                Seu relatório final deve ser um texto em formato Markdown bem estruturado e incluir:
                1. Um resumo dos principais indicadores de mercado para Açúcar e Etanol que sustentam sua análise (extraídos do contexto).
                2. Sua interpretação das tendências, volatilidade, sazonalidade e projeções.
                3. Como as notícias recentes (se disponíveis na análise do contexto) podem impactar o cenário.
                4. Uma recomendação clara e bem fundamentada para a pergunta chave.
                5. Quaisquer ressalvas, incertezas ou fatores de risco importantes a serem considerados.
                
                Utilize suas ferramentas de pesquisa web (ex: 'Perplexity Web Research Tool') se precisar de informações contextuais adicionais 
                ou para validar dados de mercado muito recentes não cobertos pela análise fornecida.
                Consulte também documentos internos relevantes (usando 'Smart Markdown Document Reader') se aplicável.
            """),
            agent=agent,
            context=context_tasks,
            expected_output=dedent(f"""
                Um relatório textual abrangente e bem fundamentado em formato Markdown.
                Este relatório deve responder diretamente à pergunta estratégica chave, ser bem estruturado,
                com justificativas baseadas nos dados e análises fornecidas no contexto, e apresentar uma conclusão clara.
                O texto Markdown deve ser o único output desta tarefa.
            """)
        )

    def compilar_relatorio_mercado_completo(self,
                                            agent: Agent,  # report_compiler_agent
                                            # [task_dados, task_analise, task_plots, task_recomendacoes]
                                            context_tasks: List[Task],
                                            output_dir_report_base: str,
                                            # Para salvar os dados originais/simulados e a análise JSON
                                            data_filename_prefix_precos: str = "dados_mercado_precos_usados",
                                            data_filename_prefix_noticias: str = "dados_mercado_noticias_usadas",
                                            analysis_json_filename_prefix: str = "analise_mercado_detalhada",
                                            markdown_report_filename: str = "relatorio_consolidado_analise_mercado.md"
                                            ) -> Task:
        """
        Define uma Task para compilar o relatório final e salvar todos os artefatos.
        O agente deve usar 'MarkdownSaverTool', 'CSVSaverTool' e 'JSONSaverTool'.
        """
        # Constrói os caminhos completos para os arquivos de saída
        # Os diretórios data_subdir e plots_subdir são criados no __init__ do Flow
        path_csv_precos = str(Path(output_dir_report_base) /
                              "dados_mercado" / f"{data_filename_prefix_precos}.csv")
        path_csv_noticias = str(Path(output_dir_report_base) /
                                "dados_mercado" / f"{data_filename_prefix_noticias}.csv")
        path_json_analise = str(Path(output_dir_report_base) /
                                "dados_mercado" / f"{analysis_json_filename_prefix}.json")
        path_md_relatorio = str(
            Path(output_dir_report_base) / markdown_report_filename)

        return Task(
            description=dedent(f"""
                Sua tarefa final é consolidar todos os resultados e artefatos do fluxo de análise de mercado e 
                gerar um relatório final abrangente em Markdown.

                Você receberá no contexto os outputs das seguintes tarefas anteriores:
                1.  Dados de Mercado (primeira task no contexto): Um dicionário contendo 'df_precos_simulados' 
                    e 'df_noticias_simuladas' (ambos como lista de dicionários), OU um dicionário com 
                    'path_precos' e 'path_noticias' se dados reais foram usados.
                2.  Resultados da Análise de Mercado (segunda task no contexto): Um dicionário detalhado com
                    as análises ('status', 'message', 'resultados.analises_por_commodity').
                3.  Informações dos Plots Gerados (terceira task no contexto): Um dicionário com 'status', 'message',
                    e 'plots_gerados_info' (lista de dicts com 'caminho_arquivo' para cada plot).
                4.  Interpretação e Recomendação do Economista (quarta task no contexto): Um texto Markdown.

                **Ações a Serem Realizadas:**

                A. **Salvar Dados e Análise Estruturada:**
                   1.  Extraia os dados de preços (lista de dicionários da chave 'df_precos_simulados' ou carregue do path) 
                       do contexto da primeira task. Salve-os em CSV em '{path_csv_precos}' usando a 'CSV Saver Tool'.
                   2.  Se dados de notícias estiverem disponíveis (chave 'df_noticias_simuladas' ou path), salve-os 
                       em CSV em '{path_csv_noticias}' usando a 'CSV Saver Tool'.
                   3.  Extraia o dicionário completo de resultados da análise de mercado (chave 'resultados' do output da segunda task)
                       e salve-o em JSON em '{path_json_analise}' usando a 'JSON Saver Tool'.

                B. **Construir e Salvar Relatório Final em Markdown:**
                   - Crie um relatório Markdown em '{path_md_relatorio}' usando a 'Markdown Saver Tool'.
                   - O relatório deve ser bem organizado e incluir:
                     a. Título: "Relatório Consolidado de Análise de Mercado (Açúcar e Etanol)" e Data da Geração.
                     b. Introdução: Fonte dos dados (simulados ou reais, período da análise).
                     c. Sumário dos Resultados da Análise de Mercado: Destaque os principais achados para Açúcar e Etanol
                        (estatísticas de preços, tendências, sazonalidade, projeções) do output da task de análise.
                     d. Visualizações Chave: Incorpore as imagens dos gráficos mais relevantes. Use os caminhos dos arquivos
                        de 'plots_gerados_info' do output da task de visualização. Certifique-se de que os caminhos
                        das imagens no Markdown sejam relativos e corretos (ex: `../visualizacoes_mercado/nome_plot.png` 
                        se o relatório está em `{output_dir_report_base}` e os plots em `{output_dir_report_base}/visualizacoes_mercado`).
                     e. Interpretação e Recomendação Estratégica do Agente Econômico: Inclua o texto completo
                        do relatório do economista (output da task de interpretação).
                     f. Conclusão Geral da Análise de Mercado.
                     g. Apêndice (Opcional): Links para os arquivos de dados CSV e JSON salvos.
                
                O output desta tarefa DEVE SER o dicionário Python completo retornado pela última ferramenta de salvamento
                (provavelmente a 'MarkdownSaverTool' para o relatório principal), ou um dicionário consolidado
                indicando os caminhos de todos os arquivos salvos.
            """),
            agent=agent,
            context=context_tasks,
            expected_output=dedent(f"""
                Um dicionário Python confirmando a criação e o salvamento de todos os artefatos finais.
                O dicionário DEVE incluir as seguintes chaves principais:
                - 'status': "sucesso" ou tipo de erro.
                - 'message': Mensagem descritiva.
                - 'path_relatorio_markdown_final': Caminho para o relatório MD consolidado (deve ser '{path_md_relatorio}').
                - 'path_dados_precos_csv': Caminho para o CSV dos dados de preços salvos.
                - 'path_dados_noticias_csv' (se aplicável): Caminho para o CSV dos dados de notícias salvos.
                - 'path_analise_completa_json': Caminho para o JSON com os resultados detalhados da análise.
                - 'paths_plots_referenciados': Lista dos caminhos dos plots que foram incluídos/referenciados.
                
                Exemplo (sucesso):
                {{
                    "status": "sucesso",
                    "message": "Relatório final de mercado e todos os artefatos de dados e análises foram salvos com sucesso.",
                    "path_relatorio_markdown_final": "{path_md_relatorio}",
                    "path_dados_precos_csv": "{path_csv_precos}",
                    "path_analise_completa_json": "{path_json_analise}",
                    "paths_plots_referenciados": ["caminho/plot1.png", ...]
                }}
            """)
        )
