from crewai import Task, Agent  # Agent importado para type hinting
from textwrap import dedent
from typing import List, Optional, Dict, Any  # Tipagem completa

# Não há necessidade de importar as tools aqui, pois elas são do agente.
# A descrição da task deve referenciar o NOME da tool que o agente deve usar.


class ClimatePreprocessingTasks:

    def carregar_dados_climaticos(self,
                                  agent: Agent,
                                  input_file_path: str,
                                  separator: str = ';',
                                  encoding: str = 'latin1'
                                  ) -> Task:
        """
        Define a Task para o agente carregar dados climáticos de um arquivo CSV.
        O agente deve usar a 'CSV Loader Tool'.
        """
        return Task(
            description=dedent(f"""
                Sua missão é carregar os dados meteorológicos brutos.
                Utilize a ferramenta 'CSV Loader Tool' para ler o arquivo CSV localizado em '{input_file_path}'.
                Ao usar a ferramenta, configure os seguintes parâmetros:
                - file_path: '{input_file_path}'
                - separator: '{separator}'
                - encoding: '{encoding}'
                
                A ferramenta retornará um dicionário com o status e os dados carregados (ou uma amostra).
                Este dicionário completo deve ser o resultado desta tarefa.
            """),
            expected_output=dedent(f"""
                Um dicionário Python detalhado, conforme retornado pela 'CSV Loader Tool'.
                Este dicionário deve conter as seguintes chaves principais:
                - 'status': String indicando o sucesso ou tipo de erro (ex: "sucesso", "erro_arquivo_nao_encontrado").
                - 'message': String com uma mensagem descritiva.
                - 'file_path': String com o caminho do arquivo processado ('{input_file_path}').
                - 'shape' (se sucesso): Dicionário com 'rows' e 'columns' (números).
                - 'columns' (se sucesso): Lista de strings com os nomes das colunas.
                - 'data_sample' (se sucesso): Lista de dicionários, onde cada dicionário representa uma das primeiras linhas dos dados.
                
                Exemplo de output de sucesso:
                {{
                    "status": "sucesso",
                    "message": "CSV '{input_file_path}' carregado com sucesso.",
                    "file_path": "{input_file_path}",
                    "shape": {{"rows": 120, "columns": 8}},
                    "columns": ["DATA", "CHUVA", "TEMP_MEDIA", ...],
                    "data_sample": [
                        {{"DATA": "2023-01-01", "CHUVA": 10, ...}},
                        {{...}}
                    ]
                }}
            """),
            agent=agent
        )

    def limpar_dados_climaticos(self,
                                agent: Agent,
                                # Task anterior (carregar_dados_climaticos)
                                context_tasks: List[Task],
                                output_cleaned_csv_path: str,  # Caminho onde a tool de limpeza DEVE salvar
                                date_column_name: str = 'DATA',
                                # Default será tratado pela tool
                                key_columns_for_nan_removal: Optional[List[str]] = None,
                                rename_columns_flag: bool = True
                                ) -> Task:
        """
        Define uma Task para o agente limpar os dados climáticos carregados.
        O agente deve usar a 'Climate Data Cleaning Tool'.
        """
        # Prepara a descrição das colunas chave para a task
        key_cols_desc = "as colunas chave default da ferramenta (geralmente 'DATA', 'CHUVA', 'TEMP_MEDIA')"
        if key_columns_for_nan_removal:
            key_cols_desc = f"as seguintes colunas chave: {key_columns_for_nan_removal}"

        return Task(
            description=dedent(f"""
                Sua responsabilidade é limpar os dados meteorológicos brutos que foram carregados pela tarefa anterior.
                O resultado da tarefa anterior (disponível no contexto) é um dicionário. Você deve usar o
                valor da chave 'file_path' desse resultado como o 'input_csv_path' para a sua ferramenta.
                
                Utilize a 'Climate Data Cleaning Tool' com os seguintes parâmetros:
                - input_csv_path: (Obtido do contexto da tarefa anterior, conforme explicado acima).
                - output_csv_path: '{output_cleaned_csv_path}' (A ferramenta deve salvar o arquivo limpo neste caminho).
                - date_column: '{date_column_name}'.
                - key_columns_for_dropna: {key_cols_desc}.
                - rename_cols_to_snake: {rename_columns_flag}.
                
                O output desta tarefa deve ser o resultado textual (string) retornado pela 
                'Climate Data Cleaning Tool', que indica o sucesso e o caminho do arquivo salvo, ou uma mensagem de erro.
            """),
            agent=agent,
            context=context_tasks,
            expected_output=dedent(f"""
                Uma string confirmando o sucesso da operação de limpeza e o caminho completo 
                onde o arquivo CSV com os dados climáticos limpos foi salvo (em '{output_cleaned_csv_path}').
                A mensagem deve incluir o shape original e o shape final dos dados.
                Exemplo de sucesso: 
                "Sucesso: Limpeza de dados climáticos concluída. Shape original: (X, Y), Shape final: (A, B). Arquivo salvo em: {output_cleaned_csv_path}"
                Ou uma string começando com "Erro Crítico:" se a limpeza falhar.
            """)
            # Se a climate_data_cleaning_tool foi refinada para retornar um Dict, ajuste o expected_output.
            # Pela análise anterior da tool, ela retornava uma string.
        )

    def gerar_resumo_dados_climaticos(self,
                                      agent: Agent,
                                      # Task anterior (limpar_dados_climaticos)
                                      context_tasks: List[Task],
                                      output_markdown_report_path: str
                                      ) -> Task:
        """
        Define uma Task para o agente gerar um resumo dos dados climáticos limpos e salvá-lo em Markdown.
        """
        return Task(
            description=dedent(f"""
                Sua tarefa é gerar um resumo informativo sobre os dados climáticos que foram limpos
                pela tarefa anterior. O resultado da tarefa de limpeza (disponível no contexto)
                é uma string que, em caso de sucesso, contém o caminho do arquivo CSV limpo.

                Seu processo será:
                1.  Extraia o caminho do arquivo CSV limpo do output da tarefa de limpeza anterior.
                    Certifique-se de que a limpeza foi bem-sucedida antes de prosseguir.
                2.  Utilize a 'CSV Loader Tool' para carregar este arquivo CSV limpo. A ferramenta
                    retornará um dicionário com uma amostra e metadados dos dados.
                3.  A partir do dicionário retornado pela 'CSV Loader Tool', extraia os dados da chave
                    'data_sample' (que é uma lista de dicionários) e passe-os para a 
                    'DataFrame General Summary Tool'. Esta ferramenta gerará um resumo com total de registros, 
                    total de colunas e uma lista dos nomes das primeiras colunas.
                4.  Com o dicionário de resumo da 'DataFrame General Summary Tool', construa um texto
                    conciso e informativo em formato Markdown.
                5.  Utilize a 'Markdown Saver Tool' para salvar este texto Markdown no caminho:
                    '{output_markdown_report_path}'.

                O output final desta tarefa deve ser o dicionário retornado pela 'Markdown Saver Tool'.
            """),
            agent=agent,
            context=context_tasks,
            expected_output=dedent(f"""
                Um dicionário Python retornado pela 'Markdown Saver Tool', indicando o status da operação
                de salvamento e o caminho do arquivo Markdown. O dicionário deve incluir:
                - 'status': (ex: "sucesso", "erro_io").
                - 'message': Mensagem descritiva (ex: "Sucesso: Conteúdo Markdown salvo com sucesso em: {output_markdown_report_path}").
                - 'file_path': Caminho completo do arquivo .md salvo ('{output_markdown_report_path}').
                Exemplo (sucesso):
                {{
                    "status": "sucesso",
                    "message": "Sucesso: Conteúdo Markdown salvo com sucesso em: {output_markdown_report_path}",
                    "file_path": "{output_markdown_report_path}"
                }}
            """)
            # Agente precisa ter: CSVLoaderTool, DataSummaryTool, MarkdownSaverTool
        )

    # A task 'salvar_dados_climaticos_processados' foi removida da definição de Tasks aqui,
    # pois a 'climate_data_cleaning_tool' (usada na task 'limpar_dados_climaticos')
    # já é responsável por salvar o arquivo CSV limpo e retornar seu caminho.
    # Se você tivesse uma etapa de transformação APÓS a limpeza que não salvasse, aí sim
    # uma task de salvamento final seria necessária.
