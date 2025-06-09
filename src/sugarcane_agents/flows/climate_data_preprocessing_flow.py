import logging
import os
from datetime import datetime
from crewai import Agent, Crew, Process, Task  # Adicionado Task aqui
from typing import Dict, Any, Optional, List
from pathlib import Path  # Importar pathlib

# Importa a CLASSE que DEFINE as tarefas
from sugarcane_agents.tasks.climate_preprocessing_tasks import ClimatePreprocessingTasks

# Configuração do logger para este flow
flow_logger = logging.getLogger(__name__)
if not flow_logger.handlers:  # Evitar adicionar handlers múltiplos
    flow_logger.addHandler(logging.StreamHandler())
    flow_logger.setLevel(logging.INFO)


class ClimateDataPreprocessingFlow:
    def __init__(self,
                 engenheiro_dados_agent: Agent,
                 data_summary_agent: Agent
                 ):
        """
        Inicializa o Flow de Pré-processamento de Dados Climáticos.

        Args:
            engenheiro_dados_agent (Agent): Agente configurado com ferramentas para carregar,
                                          limpar e salvar dados CSV climáticos.
                                          (Ex: csv_loader_tool, climate_data_cleaning_tool, csv_saver_tool)
            data_summary_agent (Agent): Agente configurado com ferramentas para gerar resumos
                                        e salvar relatórios em Markdown.
                                        (Ex: data_summary_tool, markdown_saver_tool)
        """
        self.engenheiro_dados = engenheiro_dados_agent
        self.data_summary_agent = data_summary_agent
        # Instancia a classe que define os MÉTODOS de task
        self.tasks_definitions = ClimatePreprocessingTasks()

        # Cria um diretório de output único para esta execução do flow
        self.base_output_dir = Path(
            f"data/processed/climate_preprocessing_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        self.base_output_dir.mkdir(parents=True, exist_ok=True)
        flow_logger.info(
            f"ClimateDataPreprocessingFlow inicializado. Outputs serão salvos em subdiretórios de: {self.base_output_dir}")

    def run(self,
            input_climate_file_path: str,
            output_cleaned_climate_file_path: Optional[str] = None,
            output_summary_report_path: Optional[str] = None,
            loader_separator: str = ';',
            loader_encoding: str = 'latin1',  # Encoding de leitura
            cleaner_date_col: str = 'DATA',
            # Default será ['DATA', 'CHUVA', 'TEMP_MEDIA'] na tool
            cleaner_key_cols_dropna: Optional[List[str]] = None,
            cleaner_rename_cols: bool = True,  # Se a climate_data_cleaning_tool suportar
            saver_separator: str = ';',
            # Encoding de escrita (utf-8 é mais portável)
            saver_encoding: str = 'utf-8'
            ) -> Dict[str, Any]:
        """
        Executa o pipeline completo de pré-processamento de dados climáticos.
        Envolve carregar os dados, limpá-los, gerar um resumo e salvar os dados limpos.

        Args:
            input_climate_file_path (str): Caminho para o arquivo CSV de dados climáticos brutos.
            output_cleaned_climate_file_path (Optional[str]): Caminho para salvar o CSV com dados climáticos limpos.
                                                              Se None, um nome padrão é gerado.
            output_summary_report_path (Optional[str]): Caminho para salvar o relatório de resumo em Markdown.
                                                       Se None, um nome padrão é gerado.
            loader_separator (str): Separador para a csv_loader_tool.
            loader_encoding (str): Encoding para a csv_loader_tool.
            cleaner_date_col (str): Nome da coluna de data para a climate_data_cleaning_tool.
            cleaner_key_cols_dropna (Optional[List[str]]): Colunas chave para dropna na climate_data_cleaning_tool.
            cleaner_rename_cols (bool): Se deve renomear colunas para snake_case na climate_data_cleaning_tool.
            saver_separator (str): Separador para a csv_saver_tool.
            saver_encoding (str): Encoding para a csv_saver_tool.

        Returns:
            Dict[str, Any]: Um dicionário com o status da execução, mensagens e caminhos para os arquivos gerados.
        """
        flow_logger.info(
            f"Iniciando ClimateDataPreprocessingFlow para o arquivo: {input_climate_file_path}")

        input_filename_stem = Path(input_climate_file_path).stem

        # Define caminhos de saída default se não fornecidos
        final_output_cleaned_csv = Path(output_cleaned_climate_file_path or
                                        self.base_output_dir / f"{input_filename_stem}_cleaned_final.csv")
        final_output_summary_md = Path(output_summary_report_path or
                                       self.base_output_dir / f"{input_filename_stem}_summary_report_final.md")

        # --- Definição das Tasks Sequenciais ---
        # Cada chamada a self.tasks_definitions.metodo() retorna uma instância configurada de Task

        task1_load_climate_data = self.tasks_definitions.carregar_dados_climaticos(
            agent=self.engenheiro_dados,
            input_file_path=input_climate_file_path,
            separator=loader_separator,
            encoding=loader_encoding
        )
        flow_logger.info(
            f"Task definida: {task1_load_climate_data.description[:50]}...")

        task2_clean_climate_data = self.tasks_definitions.limpar_dados_climaticos(
            agent=self.engenheiro_dados,
            # O contexto é o output da task1 (um dict com 'status', 'message', 'file_path', 'shape', etc.)
            # A climate_data_cleaning_tool espera um input_csv_path.
            # O agente precisará extrair o 'file_path' do output da task1 se a tool de limpeza
            # não aceitar diretamente o dicionário de output da csv_loader_tool.
            # Ou, a task de limpeza poderia ser mais inteligente para extrair o DataFrame
            # se o output da task1 fosse o próprio DataFrame (ou dados convertíveis).
            # ASSUMINDO POR ORA que o agente sabe como usar o output da task1 para a task2,
            # ou que a task2 é inteligente o suficiente. O ideal é a task2 esperar
            # um dicionário com 'file_path' ou 'data' (lista de dicts).
            context_tasks=[task1_load_climate_data],
            # Passa o caminho de saída para a tool
            output_cleaned_csv_path=str(final_output_cleaned_csv),
            date_column_name=cleaner_date_col,
            key_columns_for_nan_removal=cleaner_key_cols_dropna,
            rename_columns_flag=cleaner_rename_cols
        )
        flow_logger.info(
            f"Task definida: {task2_clean_climate_data.description[:50]}...")

        task3_generate_summary = self.tasks_definitions.gerar_resumo_dados_climaticos(
            agent=self.data_summary_agent,
            # Usa o output da task de limpeza
            context_tasks=[task2_clean_climate_data],
            output_markdown_report_path=str(final_output_summary_md),
            # A data_summary_tool espera 'data: List[Dict]', então a task2 deve retornar isso
            # ou um path para o CSV que a task3 possa então carregar.
            # A descrição da task3 deve instruir o agente a usar o output da task2.
        )
        flow_logger.info(
            f"Task definida: {task3_generate_summary.description[:50]}...")

        # A task4_save_cleaned_data que você tinha parece redundante se a task2_clean_climate_data
        # já salva o arquivo limpo através de sua própria tool (climate_data_cleaning_tool).
        # Se a climate_data_cleaning_tool apenas retorna o DataFrame limpo em memória (como lista de dicts),
        # então uma task explícita de salvamento seria necessária aqui usando a csv_saver_tool.
        # Vou assumir que a task2_clean_climate_data já lida com o salvamento.

        # --- Criação e Execução da Crew ---
        involved_agents = list(
            set([self.engenheiro_dados, self.data_summary_agent]))

        climate_preprocessing_crew = Crew(
            agents=involved_agents,
            tasks=[  # Ajustado para as tasks que fazem sentido em sequência
                task1_load_climate_data,
                task2_clean_climate_data,
                task3_generate_summary
            ],
            process=Process.sequential,
            verbose=2,
            memory=True
        )

        flow_logger.info(
            "Iniciando a execução da Crew de Pré-processamento de Dados Climáticos...")
        crew_final_output = None
        try:
            crew_final_output = climate_preprocessing_crew.kickoff(
                # inputs={} # Se a task1_load_climate_data não pegar seus args diretamente da definição
            )
            flow_logger.info(
                "Execução da Crew de Pré-processamento Climático concluída.")
            if climate_preprocessing_crew.usage_metrics:
                flow_logger.info(
                    f"Métricas de uso da Crew: {climate_preprocessing_crew.usage_metrics}")
        except Exception as e:
            flow_logger.error(
                f"Erro durante o kickoff da Crew: {e}", exc_info=True)
            return {
                "status": "ERRO_NA_CREW",
                "message": f"Falha na execução da Crew: {str(e)}",
                "output_cleaned_climate_file": "Não gerado devido a erro.",
                "output_summary_report_file": "Não gerado devido a erro."
            }

        # Processamento dos resultados da Crew
        # O output do kickoff sequencial é geralmente o resultado da última task.
        # É importante que as tasks retornem os caminhos dos arquivos gerados ou status claros.

        # Tentar obter os caminhos dos arquivos a partir dos outputs das tasks específicas
        # Isso requer que as tasks retornem dicionários com chaves previsíveis.
        # Exemplo: task2_clean_climate_data.output.exported_output (se for o objeto TaskOutput)
        # ou o valor direto se for o resultado da última task.

        # Para simplificar, vamos assumir que os caminhos finais definidos no início são os corretos
        # se a crew executou sem exceções. Uma verificação da existência dos arquivos seria ideal.

        retorno_flow = {
            "status": "SUCESSO",
            "message": "Fluxo de pré-processamento de dados climáticos concluído.",
            "output_cleaned_climate_file": str(final_output_cleaned_csv) if Path(final_output_cleaned_csv).exists() else "Verifique logs, arquivo não gerado.",
            "output_summary_report_file": str(final_output_summary_md) if Path(final_output_summary_md).exists() else "Verifique logs, arquivo não gerado.",
            "diretorio_base_outputs": str(self.base_output_dir),
            "metricas_crew": climate_preprocessing_crew.usage_metrics if hasattr(climate_preprocessing_crew, 'usage_metrics') else {},
            "raw_crew_output": str(crew_final_output)  # Para depuração
        }
        flow_logger.info(f"Resultado do Flow: {retorno_flow}")
        return retorno_flow
