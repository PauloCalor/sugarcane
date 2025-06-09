import logging
from datetime import datetime
from crewai import Agent, Crew, Process, Task
from typing import Dict, Any, Optional, List
from pathlib import Path
import json

# Importar a instância do agente que executará a tarefa
from sugarcane_agents.agents.cientista_dados import cientista_dados_agent
# Importar a classe que DEFINE as tarefas de modelagem (que agora inclui a de interpretação)
from sugarcane_agents.tasks.pycaret_modeling_tasks import PyCaretModelingTasks

# Configuração do logger para este flow
flow_logger = logging.getLogger(__name__)
if not flow_logger.handlers:
    flow_logger.addHandler(logging.StreamHandler())
    flow_logger.setLevel(logging.INFO)


class ModelInterpretationFlow:
    def __init__(self, data_scientist_agent_instance: Agent = cientista_dados_agent):
        """
        Inicializa o Flow de Interpretabilidade de Modelos Preditivos.

        Args:
            data_scientist_agent_instance (Agent): Instância do Agente Cientista de Dados,
                                                   configurado com as ferramentas necessárias
                                                   (CodeInterpreterTool, CSVLoaderTool, MarkdownSaverTool, etc.).
        """
        self.data_scientist = data_scientist_agent_instance
        self.modeling_tasks = PyCaretModelingTasks()

        self.run_timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.base_output_dir = Path(
            "data/relatorios/model_interpretation") / f"run_{self.run_timestamp}"
        self.base_output_dir.mkdir(parents=True, exist_ok=True)
        flow_logger.info(
            f"ModelInterpretationFlow inicializado com o agente '{self.data_scientist.role}'. "
            f"Outputs serão salvos em: {self.base_output_dir}"
        )

    def run(self,
            modelo_a_interpretar_path: str,
            tipo_modelo_interpretar: str,  # Ex: 'TCH' ou 'ATR'
            file_path_dados_para_interpretacao: str,
            # Parâmetros opcionais para a task
            ids_talhoes_explicar: Optional[List[str]] = None,
            id_column_name: Optional[str] = 'ID_TALHAO'
            ) -> Dict[str, Any]:
        """
        Executa o pipeline completo de interpretabilidade de modelo.

        Args:
            modelo_a_interpretar_path (str): Caminho para o arquivo .pkl do modelo treinado.
            tipo_modelo_interpretar (str): Uma string para contextualizar o relatório (ex: 'TCH' ou 'ATR').
            file_path_dados_para_interpretacao (str): Caminho para o dataset CSV (ex: conjunto de teste)
                                                       a ser usado para gerar as explicações.
            ids_talhoes_explicar (Optional[List[str]]): Uma lista de IDs de talhões específicos
                                                      para os quais gerar explicações locais (SHAP).
            id_column_name (Optional[str]): O nome da coluna de ID no dataset.

        Returns:
            Dict[str, Any]: Um dicionário com o status da execução, mensagens e caminhos para os artefatos gerados.
        """
        flow_logger.info(
            f"Iniciando ModelInterpretationFlow para o modelo: '{modelo_a_interpretar_path}'.")

        # Validação dos arquivos de entrada
        model_file = Path(modelo_a_interpretar_path)
        data_file = Path(file_path_dados_para_interpretacao)
        if not model_file.is_file():
            msg = f"Arquivo do modelo .pkl não encontrado: {modelo_a_interpretar_path}"
            flow_logger.error(msg)
            return {"status": "ERRO_MODELO_NAO_ENCONTRADO", "message": msg}
        if not data_file.is_file():
            msg = f"Arquivo de dados para interpretação não encontrado: {file_path_dados_para_interpretacao}"
            flow_logger.error(msg)
            return {"status": "ERRO_DADOS_NAO_ENCONTRADOS", "message": msg}

        # Define os caminhos de output para os artefatos da task
        output_plots_dir = self.base_output_dir / "interpretability_plots"
        output_report_path = self.base_output_dir / \
            f"relatorio_interpretabilidade_{tipo_modelo_interpretar.lower()}.md"

        output_plots_dir.mkdir(parents=True, exist_ok=True)

        # --- Definição da Task de Interpretabilidade ---
        interpretation_task = self.modeling_tasks.interpretar_modelo_preditivo(
            agent=self.data_scientist,
            modelo_a_interpretar_path=modelo_a_interpretar_path,
            tipo_modelo_interpretar=tipo_modelo_interpretar,
            file_path_dados_para_interpretacao=file_path_dados_para_interpretacao,
            # Passa o diretório para os plots
            output_folder_interpretacao=str(output_plots_dir),
            ids_talhoes_explicar=ids_talhoes_explicar,
            id_column_name=id_column_name
        )
        # A task de salvar o relatório está inclusa na descrição da interpretation_task,
        # que usará a MarkdownSaverTool para salvar em output_report_markdown_path.
        # Portanto, o `expected_output` da task já deve cobrir isso.

        flow_logger.info(
            f"Task definida: {interpretation_task.description[:80]}...")

        # --- Criação e Execução da Crew ---
        interpretation_crew = Crew(
            agents=[self.data_scientist],
            tasks=[interpretation_task],
            process=Process.sequential,
            verbose=2,
            memory=True  # Memória é útil para tarefas complexas com múltiplos passos
        )

        flow_logger.info(
            "Iniciando a execução da Crew de Interpretabilidade de Modelo...")
        crew_final_output = None
        try:
            crew_final_output = interpretation_crew.kickoff(inputs={})
            flow_logger.info(
                "Execução da Crew de Interpretabilidade concluída.")
            if interpretation_crew.usage_metrics:
                flow_logger.info(
                    f"Métricas de uso da Crew: {interpretation_crew.usage_metrics}")
        except Exception as e:
            flow_logger.error(
                f"Erro durante o kickoff da Crew de Interpretabilidade: {e}", exc_info=True)
            return {"status": "ERRO_NA_CREW", "message": str(e), "report_path": "Não gerado devido a erro."}

        # Processamento do resultado final
        final_output_dict = crew_final_output if isinstance(
            crew_final_output, dict) else {"raw_output": str(crew_final_output)}

        return_payload = {
            "status": final_output_dict.get("status", "SUCESSO_PARCIAL"),
            "message": final_output_dict.get("message", "Flow de interpretabilidade de modelo concluído."),
            "interpretability_report_path": final_output_dict.get("interpretability_report_path", str(output_report_path)),
            "generated_plots_directory": final_output_dict.get("generated_plots_directory", str(output_plots_dir)),
            "metricas_crew": interpretation_crew.usage_metrics if hasattr(interpretation_crew, 'usage_metrics') else {},
            "detalhes_task_output": final_output_dict
        }
        flow_logger.info(
            f"Resultado final do ModelInterpretationFlow: {return_payload}")
        return return_payload
