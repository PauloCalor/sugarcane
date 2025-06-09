import logging
from datetime import datetime
from crewai import Agent, Crew, Process, Task
from typing import Dict, Any, Optional, List
from pathlib import Path
import json

# Importar as classes que definem as tasks

from sugarcane_agents.tasks.data_preprocessing_tasks import DataPreprocessingTasks

# Importar as instâncias dos agentes necessários
from sugarcane_agents.agents.analista_dados import analista_dados_agent
from sugarcane_agents.agents.engenheiro_dados import engenheiro_dados_agent

flow_logger = logging.getLogger(__name__)
if not flow_logger.handlers:
    flow_logger.addHandler(logging.StreamHandler())
    flow_logger.setLevel(logging.INFO)


class DataQualityAndCleaningFlow:
    def __init__(self,
                 analyst_agent: Agent = analista_dados_agent,
                 data_engineer_agent: Agent = engenheiro_dados_agent):
        """
        Inicializa o Flow de Validação de Qualidade e Limpeza de Dados.
        """
        self.analista_dados = analyst_agent
        self.engenheiro_dados = data_engineer_agent
        # A task de validação foi movida para esta nova classe

        self.preprocessing_tasks = DataPreprocessingTasks()

        self.run_timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.base_output_dir = Path(
            "data/quality_and_cleaning") / f"run_{self.run_timestamp}"
        self.base_output_dir.mkdir(parents=True, exist_ok=True)
        flow_logger.info(
            f"DataQualityAndCleaningFlow inicializado. Outputs em: {self.base_output_dir}"
        )

    def run(self,
            input_raw_file_path: str,
            output_cleaned_file_path: Optional[str] = None
            ) -> Dict[str, Any]:
        """
        Executa o pipeline completo de validação de qualidade seguido pela limpeza de dados.
        """
        flow_logger.info(
            f"Iniciando DataQualityAndCleaningFlow para o arquivo: {input_raw_file_path}")

        # --- Definição dos caminhos de output ---
        path_relatorio_validacao = self.base_output_dir / \
            "relatorio_validacao_qualidade_dados.md"

        if output_cleaned_file_path is None:
            output_cleaned_file_path = str(
                self.base_output_dir / "talhoes_limpos_final.csv")
        path_relatorio_limpeza = self.base_output_dir / "relatorio_processo_de_limpeza.md"

        # --- Definição das Tasks Sequenciais ---

        # Task 1: Gerar o relatório de validação de qualidade
        task_validacao = self.quality_tasks.validar_qualidade_dos_dados(
            agent=self.analista_dados,  # O analista é bom em identificar problemas de qualidade
            file_path_dataset_principal=input_raw_file_path,
            output_report_markdown_path=str(path_relatorio_validacao),
            # Passando colunas chave para a análise. Isso pode vir como parâmetro do run() do flow.
            colunas_chave_numericas_para_faixa=[
                'PRODUTIVIDADE_REALIZADA_TCH', 'ATR_REALIZADO', 'NUM_CORTE'],
            colunas_chave_categoricas_para_unicos=[
                'CD_VARIEDADE', 'NM_AMBIENTE_PRODUCAO', 'NM_IRRIGACAO_DESC']
        )
        flow_logger.info("Task de validação de qualidade de dados definida.")

        # Task 2: Limpar os dados com base no relatório de validação
        task_limpeza = self.preprocessing_tasks.limpar_e_preparar_dataset_principal(
            agent=self.engenheiro_dados,
            file_path_dataset_entrada=input_raw_file_path,
            # Passa a task anterior como contexto
            context_validacao_qualidade_task=task_validacao,
            file_path_csv_limpo_output=output_cleaned_file_path,
            output_report_markdown_path=str(path_relatorio_limpeza)
        )
        flow_logger.info("Task de limpeza e preparação de dados definida.")

        # --- Criação e Execução da Crew ---
        quality_crew = Crew(
            agents=[self.analista_dados, self.engenheiro_dados],
            tasks=[task_validacao, task_limpeza],
            process=Process.sequential,
            verbose=2,
            memory=True
        )

        flow_logger.info(
            "Iniciando a execução da Crew de Qualidade e Limpeza de Dados...")
        crew_results = None
        try:
            crew_results = quality_crew.kickoff(inputs={})
            flow_logger.info(
                "Execução da Crew de Qualidade e Limpeza concluída.")
        except Exception as e:
            flow_logger.error(
                f"Erro durante o kickoff da Crew: {e}", exc_info=True)
            return {"status": "ERRO_NA_CREW", "message": str(e)}

        # Processamento do resultado final do flow
        final_output_dict = {}
        if hasattr(crew_results, 'tasks_output') and isinstance(crew_results.tasks_output, list) and crew_results.tasks_output:
            final_output_dict = crew_results.tasks_output[-1].exported_output
        elif crew_results:
            final_output_dict = crew_results if isinstance(crew_results, dict) else {
                "raw_output": str(crew_results)}

        return_payload = {
            "status": final_output_dict.get("status", "SUCESSO_PARCIAL"),
            "message": final_output_dict.get("message", "Flow de qualidade e limpeza concluído."),
            "validation_report_path": str(path_relatorio_validacao),
            "cleaned_dataset_path": final_output_dict.get("cleaned_dataset_path", "Verifique logs"),
            "cleaning_report_path": final_output_dict.get("cleaning_report_path", "Verifique logs"),
            "metricas_crew": quality_crew.usage_metrics if hasattr(quality_crew, 'usage_metrics') else {}
        }
        flow_logger.info(
            f"Resultado final do DataQualityAndCleaningFlow: {return_payload}")
        return return_payload
