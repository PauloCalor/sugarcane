import logging
import os
from datetime import datetime
from crewai import Agent, Crew, Process, Task
from typing import Dict, Any, Optional, List
from pathlib import Path
import json

from sugarcane_agents.tasks.data_preprocessing_tasks import DataPreprocessingTasks
from sugarcane_agents.agents.engenheiro_dados import engenheiro_dados_agent

flow_logger = logging.getLogger(__name__)
if not flow_logger.handlers:
    flow_logger.addHandler(logging.StreamHandler())
    flow_logger.setLevel(logging.INFO)


class DataPreprocessingFlow:
    def __init__(self, engenheiro_dados_agent_instance: Agent = engenheiro_dados_agent):
        self.engenheiro_dados = engenheiro_dados_agent_instance
        self.preprocessing_tasks_definitions = DataPreprocessingTasks()

        self.run_timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.base_output_dir = Path(
            f"data/processed/general_preprocessing_run_{self.run_timestamp}")
        self.base_output_dir.mkdir(parents=True, exist_ok=True)
        flow_logger.info(
            f"DataPreprocessingFlow inicializado. Outputs em: {self.base_output_dir}")

    def run(self,
            input_raw_file_path: str,
            output_processed_file_path: Optional[str] = None,
            # Parâmetros para as tasks existentes...
            csv_loader_separator: str = ';',
            csv_loader_encoding: str = 'latin1',
            clean_rename_cols: bool = True,
            clean_handle_nulls: bool = True,
            clean_categorical_fill: str = 'DESCONHECIDO_NO_FLUXO',
            clean_numeric_strategy: str = 'median',
            clean_remove_duplicates: bool = True,
            feature_eng_date_specs: Optional[List[Dict[str, str]]] = None,
            feature_eng_cycle_spec: Optional[Dict[str, str]] = None,
            csv_saver_separator: str = ';',
            csv_saver_encoding: str = 'utf-8',
            # <<< NOVOS PARÂMETROS PARA A TASK DE FILTRAGEM OPCIONAL >>>
            filter_query_final: Optional[str] = None,  # Ex: "TCH_final > 100"
            # Caminho para o arquivo filtrado
            output_filtered_file_path: Optional[str] = None
            ) -> Dict[str, Any]:
        """
        Executa o pipeline completo de pré-processamento de dados e, opcionalmente,
        filtra e exporta um subconjunto dos dados processados.
        """
        flow_logger.info(
            f"Iniciando DataPreprocessingFlow para: '{input_raw_file_path}'. Query de filtro final: {'Sim' if filter_query_final else 'Não'}.")

        input_filename_stem = Path(input_raw_file_path).stem
        if output_processed_file_path is None:
            output_processed_file_path = str(
                self.base_output_dir / f"{input_filename_stem}_processed.csv")

        # --- Definição das Tasks Sequenciais ---
        active_tasks: List[Task] = []

        task1_load_data = self.preprocessing_tasks_definitions.carregar_dados_brutos(
            agent=self.engenheiro_dados,
            input_file_path=input_raw_file_path,
            separator=csv_loader_separator,
            encoding=csv_loader_encoding
        )
        active_tasks.append(task1_load_data)

        task2_clean_data = self.preprocessing_tasks_definitions.limpar_dados_essenciais(
            agent=self.engenheiro_dados,
            context_tasks=[task1_load_data],
            rename_cols_to_snake=clean_rename_cols,
            handle_nulls=clean_handle_nulls,
            categorical_null_fill=clean_categorical_fill,
            numeric_null_strategy=clean_numeric_strategy,
            remove_duplicates=clean_remove_duplicates
        )
        active_tasks.append(task2_clean_data)

        task3_feature_engineer = self.preprocessing_tasks_definitions.aplicar_engenharia_features_dominio(
            agent=self.engenheiro_dados,
            context_tasks=[task2_clean_data],
            date_conversion_specs=feature_eng_date_specs,
            cycle_feature_spec=feature_eng_cycle_spec
        )
        active_tasks.append(task3_feature_engineer)

        task4_save_data = self.preprocessing_tasks_definitions.salvar_dados_preprocessados(
            agent=self.engenheiro_dados,
            context_tasks=[task3_feature_engineer],
            output_file_path=output_processed_file_path,
            separator=csv_saver_separator,
            encoding=csv_saver_encoding
        )
        active_tasks.append(task4_save_data)

        # <<< INCLUSÃO DA NOVA TASK DE FILTRAGEM OPCIONAL >>>
        if filter_query_final:
            if output_filtered_file_path is None:
                output_filtered_file_path = str(
                    self.base_output_dir / f"{input_filename_stem}_filtered_final.csv")

            task5_filtrar_e_exportar = self.preprocessing_tasks_definitions.filtrar_e_exportar_dados(
                agent=self.engenheiro_dados,
                # O input para esta task é o arquivo salvo pela task anterior
                input_file_path=output_processed_file_path,
                filter_query=filter_query_final,
                output_file_path=output_filtered_file_path
            )
            # Esta task não precisa de contexto da anterior se ela lê o arquivo do disco que a task anterior salvou.
            # No entanto, para garantir a ordem, podemos mantê-la.
            task5_filtrar_e_exportar.context = [task4_save_data]
            active_tasks.append(task5_filtrar_e_exportar)
            flow_logger.info(
                f"Task opcional de filtragem e exportação adicionada.")

        # --- Criação e Execução da Crew ---
        preprocessing_crew = Crew(
            agents=[self.engenheiro_dados],
            tasks=active_tasks,
            process=Process.sequential,
            verbose=2,
            memory=True
        )

        flow_logger.info(
            f"Iniciando a execução da Crew de Pré-processamento com {len(active_tasks)} tasks.")

        crew_execution_results = None
        try:
            crew_execution_results = preprocessing_crew.kickoff(inputs={})
            flow_logger.info(
                "Execução da Crew de Pré-processamento concluída.")
            # ... (log de métricas) ...
        except Exception as e:
            flow_logger.error(
                f"Erro durante o kickoff da Crew: {e}", exc_info=True)
            return {"status": "ERRO_NA_CREW", "message": str(e), "output_processed_file": "Não gerado"}

        # --- Processamento e Retorno dos Resultados do Flow ---
        # A lógica para extrair o resultado da última task e montar o retorno final permanece a mesma.
        # O retorno agora pode incluir o caminho do arquivo filtrado.
        final_output_payload = {}
        if hasattr(crew_execution_results, 'tasks_output') and isinstance(crew_execution_results.tasks_output, list) and crew_execution_results.tasks_output:
            last_task_output_obj = crew_execution_results.tasks_output[-1]
            if last_task_output_obj and hasattr(last_task_output_obj, 'exported_output'):
                final_output_payload = last_task_output_obj.exported_output if isinstance(
                    last_task_output_obj.exported_output, dict) else {"raw_last_task_output": str(last_task_output_obj.exported_output)}
        elif crew_execution_results is not None:
            final_output_payload = crew_execution_results if isinstance(
                crew_execution_results, dict) else {"raw_last_task_output": str(crew_execution_results)}

        return_status = final_output_payload.get("status", "SUCESSO_PARCIAL") if "erro" not in final_output_payload.get(
            "message", "").lower() else "ERRO_FLUXO"

        return_payload_final = {
            "status": return_status,
            "message": final_output_payload.get("message", "Fluxo de pré-processamento de dados concluído."),
            # Path do arquivo principal processado
            "output_processed_file": output_processed_file_path,
            "output_filtered_file": output_filtered_file_path if filter_query_final else "Filtro não executado.",
            "diretorio_base_outputs": str(self.base_output_dir),
            "metricas_crew": preprocessing_crew.usage_metrics if hasattr(preprocessing_crew, 'usage_metrics') else {},
            "detalhes_ultima_task": final_output_payload
        }
        flow_logger.info(
            f"Resultado final do DataPreprocessingFlow: {return_payload_final}")
        return return_payload_final

# if __name__ == '__main__':
#   ...
