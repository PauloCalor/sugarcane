# src/flows/data_integration_flow.py
import logging
from datetime import datetime
from crewai import Agent, Crew, Process, Task
from typing import Dict, Any, Optional, List
from pathlib import Path
import json

from sugarcane_agents.tasks.data_integration_tasks import DataIntegrationTasks
from sugarcane_agents.agents.engenheiro_dados import engenheiro_dados_agent

flow_logger = logging.getLogger(__name__)
if not flow_logger.handlers:
    flow_logger.addHandler(logging.StreamHandler())
    flow_logger.setLevel(logging.INFO)


class DataIntegrationFlow:
    def __init__(self, engenheiro_dados_agent_instance: Agent = engenheiro_dados_agent):
        self.engenheiro_dados = engenheiro_dados_agent_instance
        self.integration_tasks = DataIntegrationTasks()

        self.run_timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.base_output_dir = Path(
            "data/processed") / f"data_integration_run_{self.run_timestamp}"
        self.base_output_dir.mkdir(parents=True, exist_ok=True)
        flow_logger.info(
            f"DataIntegrationFlow inicializado com o agente '{self.engenheiro_dados.role}'. "
            f"Outputs serão salvos em: {self.base_output_dir}"
        )

    def run(self,
            file_path_talhoes_limpo: str,
            file_path_clima_original: str
            ) -> Dict[str, Any]:
        """
        Executa o pipeline completo de integração de dados climáticos por ciclo de cultura.
        """
        flow_logger.info(
            f"Iniciando DataIntegrationFlow. Talhões: '{file_path_talhoes_limpo}', Clima: '{file_path_clima_original}'.")

        # Define os caminhos de output para a task
        output_integrado_csv = self.base_output_dir / "talhoes_integrado_com_clima.csv"
        output_relatorio_md = self.base_output_dir / "relatorio_integracao_clima.md"

        # --- Definição da Task ---
        integration_task = self.integration_tasks.integrar_dados_climaticos_por_ciclo(
            agent=self.engenheiro_dados,
            file_path_talhoes_limpo=file_path_talhoes_limpo,
            file_path_clima_original=file_path_clima_original,
            file_path_dataset_integrado_output=str(output_integrado_csv),
            output_report_markdown_path=str(output_relatorio_md),
            # As especificações de agregação e colunas poderiam ser parametrizadas aqui também se necessário
            vars_climaticas_agg_specs=None,  # Deixa a task usar o default
            colunas_adicionais_join=None  # Deixa a task usar o default
        )
        flow_logger.info(
            f"Task definida: {integration_task.description[:70]}...")

        # --- Criação e Execução da Crew ---
        integration_crew = Crew(
            agents=[self.engenheiro_dados],
            tasks=[integration_task],
            process=Process.sequential,
            verbose=2,
            memory=True
        )

        flow_logger.info(
            "Iniciando a execução da Crew de Integração de Dados...")
        crew_final_output = None
        try:
            crew_final_output = integration_crew.kickoff(inputs={})
            flow_logger.info("Execução da Crew de Integração concluída.")
            if integration_crew.usage_metrics:
                flow_logger.info(
                    f"Métricas de uso da Crew: {integration_crew.usage_metrics}")
        except Exception as e:
            flow_logger.error(
                f"Erro durante o kickoff da Crew de Integração: {e}", exc_info=True)
            return {"status": "ERRO_NA_CREW", "message": str(e), "diretorio_output_base": str(self.base_output_dir)}

        # Processamento do resultado final do flow
        final_output_dict = crew_final_output if isinstance(
            crew_final_output, dict) else {"raw_output": str(crew_final_output)}

        return_payload = {
            "status": final_output_dict.get("status", "SUCESSO_PARCIAL"),
            "message": final_output_dict.get("message", "Flow de integração de dados concluído."),
            "integrated_dataset_path": final_output_dict.get("integrated_dataset_path", str(output_integrado_csv)),
            "integration_report_path": final_output_dict.get("integration_report_path", str(output_relatorio_md)),
            "metricas_crew": integration_crew.usage_metrics if hasattr(integration_crew, 'usage_metrics') else {}
        }
        flow_logger.info(
            f"Resultado final do DataIntegrationFlow: {return_payload}")
        return return_payload
