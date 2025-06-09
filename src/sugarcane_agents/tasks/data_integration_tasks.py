# src/tasks/data_integration_tasks.py
from crewai import Task, Agent
from textwrap import dedent
from typing import List, Optional, Dict, Any


class DataIntegrationTasks:
    """
    Agrupa as definições de tarefas relacionadas à integração e enriquecimento de datasets.
    """

    def integrar_dados_climaticos_por_ciclo(self,
                                            agent: Agent,  # engenheiro_dados_agent
                                            file_path_talhoes: str,
                                            file_path_clima: str,
                                            file_path_output_integrado: str,
                                            file_path_output_relatorio: str
                                            ) -> Task:
        """
        Define uma Task para o Engenheiro de Dados integrar dados climáticos, agregados por
        ciclo de cultura, a um dataset principal de talhões. Esta é uma tarefa complexa que
        requer a execução de código Python.
        """
        description = dedent(f"""
            Sua missão é realizar uma integração de dados complexa para enriquecer o dataset de talhões
            (localizado em '{file_path_talhoes}') com variáveis climáticas agregadas do dataset de clima
            (localizado em '{file_path_clima}').

            **Passos Detalhados Obrigatórios:**

            1.  **Escreva e Execute um Script Python (usando 'Code Interpreter Tool'):**
                Sua principal ferramenta para esta tarefa é a 'Code Interpreter Tool'. Você deve escrever um
                script Python para ser executado por ela. O script deve realizar os seguintes passos:
                
                a.  **Carregar os Datasets:** Use pandas para ler os dois arquivos CSV:
                    - df_talhoes = pd.read_csv('{file_path_talhoes}', sep=';', encoding='latin1')
                    - df_clima = pd.read_csv('{file_path_clima}', sep=';', encoding='latin1')
                
                b.  **Preparar Colunas de Data:** Converta as colunas de data para o formato datetime.
                    - Em `df_talhoes`: converta 'DATA_INICIO_CICLO' e 'DATA_FIM_CICLO'.
                    - Em `df_clima`: converta 'DT_MOVIMENTO'.
                    
                c.  **Iterar e Agregar:** Para cada linha no `df_talhoes`, realize o seguinte:
                    - Extraia o 'ID_TALHAO', a 'DATA_INICIO_CICLO' e a 'DATA_FIM_CICLO'.
                    - Filtre o `df_clima` para o período entre a data de início e fim do ciclo do talhão atual.
                    - Calcule as agregações necessárias a partir do `df_clima` filtrado (ex: soma de 'VL_PRECIPITACAO', média de 'VL_TEMPERATURAMED').
                    - Armazene o resultado da agregação junto com o 'ID_TALHAO'.

                d.  **Criar DataFrame Agregado:** Após o loop, crie um novo DataFrame com os resultados agregados para todos os talhões.

                e.  **Juntar (Merge) os DataFrames:** Realize um 'left merge' entre o `df_talhoes` original e o
                    novo DataFrame de clima agregado, usando 'ID_TALHAO' como chave.
                
                f.  **Salvar o Dataset Final:** Salve o DataFrame resultante da junção em um novo arquivo CSV
                    no caminho: '{file_path_output_integrado}'.
            
            2.  **Gerar Relatório de Integração (usando 'Markdown Saver Tool'):**
                Após a execução bem-sucedida do script Python, crie um relatório em Markdown
                resumindo o processo e os resultados, e salve-o em '{file_path_output_relatorio}'.
                O relatório deve incluir:
                - Confirmação da conclusão.
                - Dimensões (linhas, colunas) dos datasets de entrada e do dataset final integrado.
                - Lista das novas colunas climáticas agregadas que foram adicionadas.
                - Uma amostra das primeiras 5 linhas do dataset integrado.

            O output final desta tarefa deve ser um dicionário confirmando os caminhos dos arquivos gerados.
        """)

        return Task(
            description=description,
            expected_output=dedent(f"""
                Um dicionário Python estruturado confirmando a conclusão do processo.
                O dicionário DEVE incluir as seguintes chaves principais:
                - 'status': "sucesso" ou um tipo de erro.
                - 'message': Mensagem descritiva da operação geral.
                - 'integrated_dataset_path': O caminho completo para o arquivo CSV final
                  com os dados integrados (deve ser '{file_path_output_integrado}').
                - 'integration_report_path': O caminho completo para o relatório Markdown
                  que descreve o processo (deve ser '{file_path_output_relatorio}').
            """),
            agent=agent
        )
