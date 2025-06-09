import os
from datetime import datetime
# Agent e Task importados para type hinting
from crewai import Agent, Crew, Process, Task
from typing import List, Dict, Any, Optional
from pathlib import Path  # Path importado
import logging
import json  # json importado

# Importar as INSTÂNCIAS dos agentes
from sugarcane_agents.agents.cientista_dados import cientista_dados_agent, report_writer_agent
# Importar a CLASSE que DEFINE as tarefas
from sugarcane_agents.tasks.pycaret_modeling_tasks import PyCaretModelingTasks

# Configuração do logger para este flow
flow_logger = logging.getLogger(__name__)  # Definido como flow_logger
if not flow_logger.handlers:
    flow_logger.addHandler(logging.StreamHandler())
    flow_logger.setLevel(logging.INFO)


class PyCaretPredictiveModelingFlow:
    def __init__(self,
                 data_scientist_agent_instance: Agent = cientista_dados_agent,
                 report_writing_agent_instance: Agent = report_writer_agent):
        self.data_scientist = data_scientist_agent_instance
        self.report_writer = report_writing_agent_instance
        self.tasks_definitions = PyCaretModelingTasks()

        self.run_timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.base_output_dir = Path(
            "data/relatorios") / f"pycaret_modeling_run_{self.run_timestamp}"
        self.pycaret_artifacts_path = self.base_output_dir / "pycaret_artifacts"

        self.base_output_dir.mkdir(parents=True, exist_ok=True)
        self.pycaret_artifacts_path.mkdir(parents=True, exist_ok=True)

        flow_logger.info(  # Uso correto de flow_logger
            f"PyCaretPredictiveModelingFlow inicializado. Outputs em: {self.base_output_dir}")
        flow_logger.info(  # Uso correto de flow_logger
            f"Artefatos do PyCaret (modelos, plots) serão direcionados para subpastas de: {self.pycaret_artifacts_path}")

    def run_training_pipeline(self,
                              input_processed_data_path: str,
                              target_column: str,
                              model_name_prefix: str,
                              model_type: str = 'regression',
                              budget_time_minutes: Optional[int] = 5,
                              evaluation_metric: Optional[str] = None,
                              include_models: Optional[List[str]] = None,
                              exclude_models: Optional[List[str]] = None,
                              train_size: float = 0.7,
                              preprocess_pycaret: bool = True,
                              numeric_imputation_strategy: str = 'mean',
                              categorical_imputation_strategy: str = 'mode',
                              fold_strategy_cv: str = 'kfold',
                              num_folds_cv: int = 5
                              ) -> Dict[str, Any]:
        flow_logger.info(  # Uso correto de flow_logger
            f"Iniciando pipeline de TREINAMENTO PyCaret. Target='{target_column}', Prefixo='{model_name_prefix}', Tipo='{model_type}'.")

        input_file = Path(input_processed_data_path)
        if not input_file.is_file():
            msg = f"Arquivo de dados processados não encontrado: {input_processed_data_path}"
            flow_logger.error(msg)  # Uso correto de flow_logger
            return {"status": "ERRO_ARQUIVO_ENTRADA", "message": msg}

        train_eval_task = self.tasks_definitions.train_evaluate_model(
            agent=self.data_scientist,
            input_data_path=str(input_file),
            target_column=target_column,
            pycaret_models_store_path=str(self.pycaret_artifacts_path),
            model_name_prefix=model_name_prefix,
            model_type=model_type,
            budget_time_minutes=budget_time_minutes,
            evaluation_metric=evaluation_metric,
            include_models=include_models,
            exclude_models=exclude_models,
            train_size=train_size,
            preprocess=preprocess_pycaret,
            numeric_imputation=numeric_imputation_strategy,
            categorical_imputation=categorical_imputation_strategy,
            fold_strategy=fold_strategy_cv,
            fold=num_folds_cv
        )
        # Uso correto de flow_logger
        flow_logger.info(
            f"Task definida: {train_eval_task.description[:60]}...")

        report_md_file_path = self.base_output_dir / \
            f"relatorio_tecnico_modelo_{model_name_prefix}_{self.run_timestamp}.md"
        metrics_json_file_path = self.base_output_dir / \
            f"metricas_detalhadas_modelo_{model_name_prefix}_{self.run_timestamp}.json"

        generate_report_task = self.tasks_definitions.generate_model_report(
            agent=self.report_writer,
            context_tasks=[train_eval_task],
            target_variable_name=target_column,
            model_name_prefix_for_report=model_name_prefix,
            output_report_markdown_path=str(report_md_file_path),
            output_metrics_json_path=str(metrics_json_file_path)
        )
        # Uso correto de flow_logger
        flow_logger.info(
            f"Task definida: {generate_report_task.description[:60]}...")

        training_crew = Crew(
            agents=[self.data_scientist, self.report_writer],
            tasks=[train_eval_task, generate_report_task],
            process=Process.sequential,
            verbose=2,
            memory=True
        )

        # Uso correto de flow_logger
        flow_logger.info(
            "Iniciando execução do Crew de Treinamento de Modelo PyCaret...")
        crew_execution_results = None
        try:
            crew_execution_results = training_crew.kickoff(inputs={})
            # Uso correto de flow_logger
            flow_logger.info("Execução da Crew de Treinamento concluída.")
            if training_crew.usage_metrics:
                flow_logger.info(  # Uso correto de flow_logger
                    f"Métricas de uso da Crew: {training_crew.usage_metrics}")
        except Exception as e:
            flow_logger.error(  # Uso correto de flow_logger
                f"Erro durante o kickoff da Crew de Treinamento: {e}", exc_info=True)
            return {
                "status": "ERRO_NA_CREW", "message": f"Falha na execução da Crew de Treinamento: {str(e)}",
                "model_saved_at": "Não gerado", "report_markdown_path": "Não gerado", "metrics_json_path": "Não gerado"
            }

        final_output_from_last_task = {}
        if hasattr(crew_execution_results, 'tasks_output') and isinstance(crew_execution_results.tasks_output, list) and crew_execution_results.tasks_output:
            last_task_output_obj = crew_execution_results.tasks_output[-1]
            if last_task_output_obj and hasattr(last_task_output_obj, 'exported_output'):
                final_output_from_last_task = last_task_output_obj.exported_output if isinstance(
                    last_task_output_obj.exported_output, dict) else {"raw_last_task_output": str(last_task_output_obj.exported_output)}
        elif crew_execution_results is not None:
            final_output_from_last_task = crew_execution_results if isinstance(
                crew_execution_results, dict) else {"raw_last_task_output": str(crew_execution_results)}

        model_path_from_training_task = "Não especificado ou falha na task de treino"
        if hasattr(crew_execution_results, 'tasks_output') and isinstance(crew_execution_results.tasks_output, list) and len(crew_execution_results.tasks_output) > 0:
            first_task_output_obj = crew_execution_results.tasks_output[0]
            if first_task_output_obj and hasattr(first_task_output_obj, 'exported_output') and isinstance(first_task_output_obj.exported_output, dict):
                model_path_from_training_task = first_task_output_obj.exported_output.get(
                    'model_saved_path', model_path_from_training_task)

        flow_final_status = final_output_from_last_task.get(
            "status", "SUCESSO_PARCIAL") if "erro" not in final_output_from_last_task.get("message", "").lower() else "ERRO_FLUXO"

        return_payload = {
            "status": flow_final_status,
            "message": final_output_from_last_task.get("message", "Pipeline de treinamento PyCaret concluído."),
            "target_column_model": target_column,
            "model_name_prefix_used": model_name_prefix,
            "model_saved_at": model_path_from_training_task,
            "report_markdown_path": str(report_md_file_path) if Path(report_md_file_path).exists() else "Relatório MD não gerado ou falha.",
            "metrics_json_path": str(metrics_json_file_path) if Path(metrics_json_file_path).exists() else "Métricas JSON não geradas ou falha.",
            "pycaret_artifacts_base_path": str(self.pycaret_artifacts_path),
            "detailed_crew_results": final_output_from_last_task,
            "metricas_crew": training_crew.usage_metrics if hasattr(training_crew, 'usage_metrics') else {}
        }
        flow_logger.info(  # Uso correto de flow_logger
            f"Resultado final do PyCaretPredictiveModelingFlow (Treinamento): {return_payload}")
        return return_payload

    def run_prediction_pipeline(self,
                                model_pipeline_path: str,
                                new_data_csv_path: str,
                                output_predictions_csv_path: Optional[str] = None
                                ) -> Dict[str, Any]:
        flow_logger.info(  # Uso correto de flow_logger
            f"Iniciando pipeline de PREDIÇÃO PyCaret. Modelo: '{model_pipeline_path}', Novos Dados: '{new_data_csv_path}'.")

        model_file = Path(model_pipeline_path)
        data_file = Path(new_data_csv_path)  # Definido aqui
        if not model_file.is_file():
            msg = f"Arquivo do modelo .pkl não encontrado: {model_pipeline_path}"
            flow_logger.error(msg)  # Uso correto de flow_logger
            return {"status": "ERRO_MODELO_NAO_ENCONTRADO", "message": msg}
        if not data_file.is_file():
            msg = f"Arquivo de novos dados não encontrado: {new_data_csv_path}"
            flow_logger.error(msg)  # Uso correto de flow_logger
            return {"status": "ERRO_NOVOS_DADOS_NAO_ENCONTRADOS", "message": msg}

        final_output_predictions_path = None  # Definido aqui
        if output_predictions_csv_path:
            final_output_predictions_path_obj = Path(
                output_predictions_csv_path)
            final_output_predictions_path_obj.parent.mkdir(
                parents=True, exist_ok=True)
            final_output_predictions_path = str(
                final_output_predictions_path_obj)
        else:
            # data_file definido acima
            pred_filename = f"predicoes_{model_file.stem}_{data_file.stem}_{self.run_timestamp}.csv"
            final_output_predictions_path = str(
                self.base_output_dir / pred_filename)
            Path(final_output_predictions_path).parent.mkdir(
                parents=True, exist_ok=True)

        prediction_task = self.tasks_definitions.predict_with_model(
            agent=self.data_scientist,
            model_pipeline_path=model_pipeline_path,
            new_data_path=new_data_csv_path,
        )
        # Uso correto de flow_logger
        flow_logger.info(
            f"Task definida: {prediction_task.description[:60]}...")

        prediction_crew = Crew(
            agents=[self.data_scientist],
            tasks=[prediction_task],
            process=Process.sequential,
            verbose=2,
            memory=False
        )

        # Uso correto de flow_logger
        flow_logger.info("Iniciando execução do Crew de predição PyCaret...")
        crew_pred_results = None
        try:
            crew_pred_results = prediction_crew.kickoff(inputs={})
            # Uso correto de flow_logger
            flow_logger.info("Execução da Crew de predição concluída.")
            if prediction_crew.usage_metrics:
                flow_logger.info(  # Uso correto de flow_logger AQUI
                    f"Métricas de uso da Crew: {prediction_crew.usage_metrics}")
        except Exception as e:
            flow_logger.error(  # Uso correto de flow_logger AQUI
                f"Erro durante o kickoff da Crew de Predição: {e}", exc_info=True)
            return {"status": "ERRO_NA_CREW_PREDICAO", "message": str(e)}

        prediction_output_payload = {}
        if hasattr(crew_pred_results, 'tasks_output') and isinstance(crew_pred_results.tasks_output, list) and crew_pred_results.tasks_output:
            prediction_output_payload = crew_pred_results.tasks_output[-1].exported_output
        elif crew_pred_results is not None:
            prediction_output_payload = crew_pred_results

        return_status_pred = prediction_output_payload.get("status", "SUCESSO_PARCIAL") if isinstance(
            prediction_output_payload, dict) and "erro" not in prediction_output_payload.get("message", "").lower() else "ERRO_FLUXO_PREDICAO"

        return_payload_pred = {
            "status": return_status_pred,
            "message": prediction_output_payload.get("message", "Pipeline de predição PyCaret concluído.") if isinstance(prediction_output_payload, dict) else "Predição concluída.",
            "model_used": model_pipeline_path,
            "new_data_input_path": new_data_csv_path,
            "predictions_data": prediction_output_payload.get("predictions_output") if isinstance(prediction_output_payload, dict) else None,
            "predictions_output_file": "Não salvo pela predict_tool (verifique se implementou task de salvamento)" if not output_predictions_csv_path else final_output_predictions_path,
            "metricas_crew": prediction_crew.usage_metrics if hasattr(prediction_crew, 'usage_metrics') else {}
        }
        flow_logger.info(  # Uso correto de flow_logger AQUI
            f"Resultado final do PyCaretPredictiveModelingFlow (Predição): {return_payload_pred}")
        return return_payload_pred
