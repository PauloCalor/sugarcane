# src/flows/agronomic_recommendation_flow.py
import logging
from datetime import datetime
from crewai import Agent, Crew, Process
from typing import Dict, Any
from pathlib import Path
import json

from sugarcane_agents.tasks.agronomic_analysis_tasks import AgronomicAnalysisTasks
from sugarcane_agents.agents.agronomo_perplexity import agronomo_perplexity_agent

flow_logger = logging.getLogger(__name__)
if not flow_logger.handlers:
    flow_logger.addHandler(logging.StreamHandler())
    flow_logger.setLevel(logging.INFO)


class AgronomicRecommendationFlow:
    def __init__(self, agronomo_especialista: Agent = agronomo_perplexity_agent):
        self.agronomo_agent = agronomo_especialista
        self.agronomic_tasks = AgronomicAnalysisTasks()

        self.run_timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.base_output_dir = Path(
            "data/relatorios/recomendacao_manejo") / f"run_{self.run_timestamp}"
        self.base_output_dir.mkdir(parents=True, exist_ok=True)
        flow_logger.info(
            f"AgronomicRecommendationFlow inicializado. Outputs em: {self.base_output_dir}"
        )

    def run(self, contexto_agronomico: str) -> Dict[str, Any]:
        flow_logger.info(
            f"Iniciando AgronomicRecommendationFlow com o contexto: '{contexto_agronomico[:100]}...'")

        report_filename = f"recomendacao_manejo_{self.run_timestamp}.md"
        output_report_path = self.base_output_dir / report_filename

        recommendation_task = self.agronomic_tasks.recomendar_praticas_de_manejo(
            agent=self.agronomo_agent,
            contexto_agronomico=contexto_agronomico,
            output_report_markdown_path=str(output_report_path)
        )

        recommendation_crew = Crew(
            agents=[self.agronomo_agent],
            tasks=[recommendation_task],
            process=Process.sequential,
            verbose=2
        )

        flow_logger.info(
            "Iniciando a execução da Crew de Recomendação de Manejo...")
        crew_final_output = None
        try:
            crew_final_output = recommendation_crew.kickoff(inputs={})
            flow_logger.info(
                "Execução da Crew de Recomendação de Manejo concluída.")
            if recommendation_crew.usage_metrics:
                flow_logger.info(
                    f"Métricas de uso da Crew: {recommendation_crew.usage_metrics}")
        except Exception as e:
            flow_logger.error(f"Erro no kickoff da Crew: {e}", exc_info=True)
            return {"status": "ERRO_NA_CREW", "message": str(e), "report_path": "Não gerado"}

        final_output_dict = crew_final_output if isinstance(
            crew_final_output, dict) else {"raw_output": str(crew_final_output)}

        return {
            "status": final_output_dict.get("status", "SUCESSO_PARCIAL"),
            "message": final_output_dict.get("message", "Flow de recomendação de manejo concluído."),
            "report_markdown_path": final_output_dict.get("file_path", "Verifique logs."),
            "metricas_crew": recommendation_crew.usage_metrics if hasattr(recommendation_crew, 'usage_metrics') else {}
        }
