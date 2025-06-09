# src/flows/viability_analysis_flow.py
import logging
from datetime import datetime
from crewai import Agent, Crew, Process, Task
from typing import Dict, Any, Optional
from pathlib import Path
import json

# Importa a nova classe que DEFINE as tarefas agronômicas
from sugarcane_agents.tasks.agronomic_analysis_tasks import AgronomicAnalysisTasks
# Importa a INSTÂNCIA do agente especialista
from sugarcane_agents.agents.agronomo_perplexity import agronomo_perplexity_agent

flow_logger = logging.getLogger(__name__)
if not flow_logger.handlers:
    flow_logger.addHandler(logging.StreamHandler())
    flow_logger.setLevel(logging.INFO)


class ViabilityAnalysisFlow:
    def __init__(self, agronomo_especialista: Agent = agronomo_perplexity_agent):
        """
        Inicializa o Flow de Análise de Viabilidade de Nova Variedade.

        Args:
            agronomo_especialista (Agent): Instância do Agente Agrônomo Pesquisador,
                                           configurado com as ferramentas de pesquisa e análise.
        """
        self.agronomo_agent = agronomo_especialista
        self.tasks_definitions = AgronomicAnalysisTasks()

        self.run_timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.base_output_dir = Path(
            "data/relatorios/analise_viabilidade") / f"run_{self.run_timestamp}"
        self.base_output_dir.mkdir(parents=True, exist_ok=True)
        flow_logger.info(
            f"ViabilityAnalysisFlow inicializado com o agente '{self.agronomo_agent.role}'. "
            f"Outputs serão salvos em: {self.base_output_dir}"
        )

    def run(self,
            nome_nova_variedade: str,
            file_path_principal_talhoes: str
            ) -> Dict[str, Any]:
        """
        Executa o pipeline completo de análise de viabilidade para uma nova variedade.
        """
        flow_logger.info(
            f"Iniciando ViabilityAnalysisFlow para a variedade: '{nome_nova_variedade}'.")

        # Validação do arquivo de entrada
        input_file = Path(file_path_principal_talhoes)
        if not input_file.is_file():
            msg = f"Arquivo de dados de talhões não encontrado: {file_path_principal_talhoes}"
            flow_logger.error(msg)
            return {"status": "ERRO_ARQUIVO_ENTRADA", "message": msg}

        # Define o caminho de saída para o relatório final
        report_filename = f"parecer_viabilidade_{nome_nova_variedade.lower().replace(' ','_')}_{self.run_timestamp}.md"
        output_report_path = self.base_output_dir / report_filename

        # --- Definição da Task ---
        viability_task = self.tasks_definitions.analisar_viabilidade_nova_variedade(
            agent=self.agronomo_agent,
            nome_nova_variedade=nome_nova_variedade,
            file_path_principal_talhoes=str(input_file),
            output_report_markdown_path=str(output_report_path)
        )
        flow_logger.info(
            f"Task definida: {viability_task.description[:70]}...")

        # --- Criação e Execução da Crew ---
        viability_crew = Crew(
            agents=[self.agronomo_agent],
            tasks=[viability_task],
            process=Process.sequential,
            verbose=2,
            memory=True
        )

        flow_logger.info(
            f"Iniciando a execução da Crew de Análise de Viabilidade...")
        crew_final_output = None
        try:
            crew_final_output = viability_crew.kickoff(inputs={})
            flow_logger.info(
                "Execução da Crew de Análise de Viabilidade concluída.")
            if viability_crew.usage_metrics:
                flow_logger.info(
                    f"Métricas de uso da Crew: {viability_crew.usage_metrics}")
        except Exception as e:
            flow_logger.error(
                f"Erro durante o kickoff da Crew: {e}", exc_info=True)
            return {"status": "ERRO_NA_CREW", "message": str(e), "report_path": "Não gerado devido a erro."}

        # Processamento do resultado final
        final_output_dict = crew_final_output if isinstance(
            crew_final_output, dict) else {"raw_output": str(crew_final_output)}

        return_payload = {
            "status": final_output_dict.get("status", "SUCESSO_PARCIAL"),
            "message": final_output_dict.get("message", "Flow de análise de viabilidade concluído."),
            "report_markdown_path": final_output_dict.get("file_path", "Verifique logs, caminho não retornado pela task."),
            "metricas_crew": viability_crew.usage_metrics if hasattr(viability_crew, 'usage_metrics') else {}
        }
        flow_logger.info(
            f"Resultado final do ViabilityAnalysisFlow: {return_payload}")
        return return_payload
