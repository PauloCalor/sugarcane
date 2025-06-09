import logging
import os
import json
from datetime import datetime
from typing import List, Dict, Any, Optional, Literal  # Adicionado Literal
from pathlib import Path

from crewai import Agent, Crew, Process, Task

# Importa a instância do agente.
from sugarcane_agents.agents.analista_dados import analista_dados_agent
# Importa a classe que define as tasks de EDA
from sugarcane_agents.tasks.exploratory_data_analysis_tasks import ExploratoryDataAnalysisTasks

flow_logger = logging.getLogger(__name__)
if not flow_logger.handlers:
    flow_logger.addHandler(logging.StreamHandler())
    flow_logger.setLevel(logging.INFO)


class DataExplorationFlow:
    def __init__(self, analista_agent_instance: Agent = analista_dados_agent):
        self.analista_agent = analista_agent_instance

        if not hasattr(self.analista_agent, 'tools') or not self.analista_agent.tools:
            flow_logger.warning(
                f"O agente '{self.analista_agent.role}' parece não ter tools configuradas. "
                "As tasks de exploração de dados podem falhar."
            )
        # Instancia a classe de tasks
        self.eda_tasks_definitions = ExploratoryDataAnalysisTasks()
        self.run_timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.base_output_dir = Path(
            "data/relatorios/exploracao_dados") / f"run_{self.run_timestamp}"
        self.base_output_dir.mkdir(parents=True, exist_ok=True)
        flow_logger.info(
            f"DataExplorationFlow inicializado com o agente '{self.analista_agent.role}'. "
            f"Outputs serão salvos em subdiretórios de '{self.base_output_dir}'."
        )

    def run(self,
            data_file_path: str,
            # Parâmetros para as tasks existentes
            variaveis_chave_distribuicao: Optional[List[str]] = None,
            colunas_data_tendencia: Optional[List[str]] = None,
            colunas_valor_tendencia: Optional[List[str]] = None,
            aggregation_method_tendencia: Literal['mean', 'sum'] = 'mean',
            plot_specs_visualizacao: Optional[List[Dict[str, Any]]] = None,
            # Novos parâmetros para a task de análise bivariada com o alvo
            target_variable_bivariate: str = 'PRODUTIVIDADE_REALIZADA_TCH',
            continuous_predictors_bivariate: Optional[List[str]] = None,
            categorical_predictors_bivariate: Optional[List[str]] = None,
            # Controle de quais análises executar
            analyses_to_run: Optional[List[str]] = None
            ) -> Dict[str, Any]:
        """
        Executa o pipeline completo de Análise Exploratória de Dados (EDA).
        Permite selecionar quais análises executar através do parâmetro 'analyses_to_run'.
        Tipos de análise disponíveis: "estatisticas", "correlacoes", "distribuicoes", 
                                   "tendencias", "bivariada_alvo", "visualizacoes_gerais".
        """
        flow_logger.info(
            f"Iniciando DataExplorationFlow para o arquivo de dados: '{data_file_path}'")

        input_file = Path(data_file_path)
        if not input_file.is_file():
            msg = f"Arquivo de dados de entrada não encontrado: {data_file_path}"
            flow_logger.error(msg)
            return {"status": "ERRO_ARQUIVO_ENTRADA", "message": msg, "outputs_gerados_paths": {}}

        if analyses_to_run is None:
            analyses_to_run = ["estatisticas", "correlacoes", "distribuicoes",
                               "tendencias", "bivariada_alvo", "visualizacoes_gerais"]

        # Definição dos caminhos de output
        path_estatisticas_csv = self.base_output_dir / \
            "estatisticas_descritivas_completas.csv"
        dir_visualizacoes = self.base_output_dir / "visualizacoes"
        path_correlacoes_csv = self.base_output_dir / "matriz_correlacao_numerica.csv"
        path_correlacoes_img = dir_visualizacoes / "correlacao_numerica_heatmap.png"
        path_distribuicao_report_csv = self.base_output_dir / \
            "relatorio_analise_distribuicao.csv"
        dir_distribuicao_plots = dir_visualizacoes / "distribuicoes_variaveis"
        path_tendencias_report_csv = self.base_output_dir / \
            "relatorio_tendencias_temporais.csv"
        dir_tendencias_plots = dir_visualizacoes / "series_temporais_anuais"
        dir_bivariada_plots = dir_visualizacoes / \
            f"analise_bivariada_{target_variable_bivariate.lower().replace(' ', '_')}"
        path_bivariada_report_md = self.base_output_dir / \
            f"relatorio_analise_bivariada_{target_variable_bivariate.lower().replace(' ', '_')}.md"
        dir_visualizacoes_gerais = dir_visualizacoes / "exploratoria_geral_custom"

        for p_dir in [dir_visualizacoes, dir_distribuicao_plots, dir_tendencias_plots, dir_bivariada_plots, dir_visualizacoes_gerais, path_estatisticas_csv.parent]:
            p_dir.mkdir(parents=True, exist_ok=True)

        flow_logger.info(
            f"Diretórios de output preparados em: {self.base_output_dir}")

        active_tasks: List[Task] = []

        # Defaults para listas de colunas (usados se os parâmetros do flow.run() forem None)
        default_vars_distribuicao = [
            'TCH', 'ATR_CALCULADO', 'TEMP_MEDIA_ANO_CELSIUS', 'CHUVA_TOTAL_ANO_MM']
        default_plot_specs = [
            {"plot_type": "histogram", "x_columns": [
                'TCH', 'ATR_CALCULADO', 'IDADE_CORTE_ATUAL_ANOS']},
            # x_columns para boxplot é a categórica
            {"plot_type": "boxplot", "x_columns": [
                "ID_REGIAO_ADM"], "y_column": "TCH"},
            {"plot_type": "scatter", "x_columns": [
                "CHUVA_TOTAL_ANO_MM_ESTACAO"], "y_column": "TCH"}
        ]
        default_continuous_bivariate = [
            'SOMA_PRECIPITACAO_CICLO_mm', 'MEDIA_TEMP_MEDIA_CICLO_C']
        default_categorical_bivariate = ['CD_VARIEDADE', 'NR_CORTE']

        if "estatisticas" in analyses_to_run:
            task_estatisticas = self.eda_tasks_definitions.gerar_estatisticas_descritivas(
                agent=self.analista_agent, data_file_path=str(input_file),
                output_csv_path=str(path_estatisticas_csv)
            )
            active_tasks.append(task_estatisticas)
            flow_logger.info(f"Task adicionada: Estatísticas Descritivas.")

        def run(self,
                data_file_path: str,
                # Parâmetros para as tasks existentes
                variaveis_chave_distribuicao: Optional[List[str]] = None,
                colunas_data_tendencia: Optional[List[str]] = None,
                colunas_valor_tendencia: Optional[List[str]] = None,
                aggregation_method_tendencia: Literal['mean', 'sum'] = 'mean',
                plot_specs_visualizacao: Optional[List[Dict[str, Any]]] = None,
                # Novos parâmetros para a task de análise bivariada com o alvo
                target_variable_bivariate: str = 'PRODUTIVIDADE_REALIZADA_TCH',
                continuous_predictors_bivariate: Optional[List[str]] = None,
                categorical_predictors_bivariate: Optional[List[str]] = None,
                # Parâmetro para listar valores únicos
                colunas_para_listar_unicos: Optional[List[str]] = None,
                # Controle de quais análises executar
                analyses_to_run: Optional[List[str]] = None
                ) -> Dict[str, Any]:
            ...
            if analyses_to_run and "listar_valores_unicos" in analyses_to_run:
                if colunas_para_listar_unicos is not None:
                    # Para cada coluna, cria uma task
                    for col_unica in colunas_para_listar_unicos:
                        task_unicos = self.eda_tasks_definitions.listar_valores_unicos_de_coluna(
                            agent=self.analista_agent,
                            file_path_dataset=str(input_file),
                            nome_coluna_analise=col_unica
                            # Nota: O output aqui seria uma string, que pode ser coletada no final do flow.
                        )
                        active_tasks.append(task_unicos)
                        flow_logger.info(
                            f"Task adicionada: Listar valores únicos para '{col_unica}'.")
                else:
                    flow_logger.warning(
                        "colunas_para_listar_unicos não foi definido.")
        if "correlacoes" in analyses_to_run:
            task_correlacoes = self.eda_tasks_definitions.analisar_correlacoes_num(
                agent=self.analista_agent, data_file_path=str(input_file),
                output_csv_path=str(path_correlacoes_csv), output_img_path=str(path_correlacoes_img)
            )
            active_tasks.append(task_correlacoes)
            flow_logger.info(f"Task adicionada: Análise de Correlações.")

        if "distribuicoes" in analyses_to_run:
            task_distribuicoes = self.eda_tasks_definitions.analisar_distribuicao_variaveis_chave(
                agent=self.analista_agent, data_file_path=str(input_file),
                variaveis_chave=variaveis_chave_distribuicao if variaveis_chave_distribuicao is not None else default_vars_distribuicao,
                output_report_path=str(path_distribuicao_report_csv), output_plots_dir=str(dir_distribuicao_plots)
            )
            active_tasks.append(task_distribuicoes)
            flow_logger.info(f"Task adicionada: Análise de Distribuição.")

        if "tendencias" in analyses_to_run:
            if colunas_data_tendencia and colunas_valor_tendencia:
                date_col_for_trend = colunas_data_tendencia[0]
                task_tendencias = self.eda_tasks_definitions.analisar_tendencias_temporais_simples(
                    agent=self.analista_agent, data_file_path=str(input_file),
                    date_column=date_col_for_trend, value_columns=colunas_valor_tendencia,
                    aggregation_method=aggregation_method_tendencia,
                    output_report_path=str(path_tendencias_report_csv), output_plots_dir=str(dir_tendencias_plots)
                )
                active_tasks.append(task_tendencias)
                flow_logger.info(
                    f"Task adicionada: Análise de Tendência Temporal.")
            else:
                flow_logger.info(
                    "Análise de tendência solicitada, mas colunas de data ou valor não fornecidas. Task não adicionada.")

        if "bivariada_alvo" in analyses_to_run:  # <<< NOVA TASK ADICIONADA AQUI >>>
            task_analise_bivariada = self.eda_tasks_definitions.analisar_relacao_com_alvo(
                agent=self.analista_agent,
                file_path_dataset=str(input_file),
                output_folder_plots=str(dir_bivariada_plots),
                output_report_markdown_path=str(path_bivariada_report_md),
                target_variable=target_variable_bivariate,
                continuous_predictor_vars=continuous_predictors_bivariate if continuous_predictors_bivariate is not None else default_continuous_bivariate,
                categorical_predictor_vars=categorical_predictors_bivariate if categorical_predictors_bivariate is not None else default_categorical_bivariate
            )
            active_tasks.append(task_analise_bivariada)
            flow_logger.info(
                f"Task adicionada: Análise Bivariada com Variável Alvo '{target_variable_bivariate}'.")

        if "visualizacoes_gerais" in analyses_to_run:
            task_visualizacoes = self.eda_tasks_definitions.gerar_visualizacoes_exploratorias(
                agent=self.analista_agent, data_file_path=str(input_file),
                plot_specs=plot_specs_visualizacao if plot_specs_visualizacao is not None else default_plot_specs,
                output_base_dir=str(dir_visualizacoes_gerais)
            )
            active_tasks.append(task_visualizacoes)
            flow_logger.info(
                f"Task adicionada: Geração de Visualizações Exploratórias Gerais.")

        if not active_tasks:
            msg = "Nenhuma task de EDA foi configurada para execução."
            flow_logger.warning(msg)
            return {"status": "AVISO_NENHUMA_TASK_EDA", "message": msg, "outputs_gerados_paths": {}}

        eda_crew = Crew(
            agents=[self.analista_agent], tasks=active_tasks,
            process=Process.sequential, verbose=2, memory=True
        )
        flow_logger.info(
            f"Iniciando a execução da Crew de Exploração de Dados com {len(active_tasks)} tasks.")

        crew_kickoff_results = None
        try:
            crew_kickoff_results = eda_crew.kickoff(inputs={})
            flow_logger.info(
                "Execução da Crew de Exploração de Dados concluída.")
            if hasattr(eda_crew, 'usage_metrics') and eda_crew.usage_metrics:
                flow_logger.info(
                    f"Métricas de uso da Crew: {eda_crew.usage_metrics}")
        except Exception as e:
            flow_logger.error(
                f"Erro durante o kickoff da Crew de Exploração: {e}", exc_info=True)
            return {
                "flow_name": "DataExplorationFlow", "status": "ERRO_NA_CREW",
                "data_file_processed": data_file_path, "error_message": str(e),
                "timestamp_completion": datetime.now().isoformat(), "outputs_gerados_paths": {}
            }

        outputs_gerados = {}
        if "estatisticas" in analyses_to_run:
            outputs_gerados["estatisticas_descritivas_csv"] = str(
                path_estatisticas_csv)
        if "correlacoes" in analyses_to_run:
            outputs_gerados["matriz_correlacao_csv"] = str(
                path_correlacoes_csv)
            outputs_gerados["heatmap_correlacao_png"] = str(
                path_correlacoes_img)
        if "distribuicoes" in analyses_to_run:
            outputs_gerados["relatorio_distribuicao_csv"] = str(
                path_distribuicao_report_csv)
            outputs_gerados["diretorio_plots_distribuicao"] = str(
                dir_distribuicao_plots)
        # Verifica se a task foi realmente adicionada
        if "tendencias" in analyses_to_run and colunas_data_tendencia and colunas_valor_tendencia:
            outputs_gerados["relatorio_tendencias_csv"] = str(
                path_tendencias_report_csv)
            outputs_gerados["diretorio_plots_tendencias"] = str(
                dir_tendencias_plots)
        if "bivariada_alvo" in analyses_to_run:
            outputs_gerados["relatorio_analise_bivariada_md"] = str(
                path_bivariada_report_md)
            outputs_gerados["diretorio_plots_bivariada"] = str(
                dir_bivariada_plots)
        if "visualizacoes_gerais" in analyses_to_run:
            outputs_gerados["diretorio_visualizacoes_gerais"] = str(
                dir_visualizacoes_gerais)

        task_execution_details = []
        if hasattr(crew_kickoff_results, 'tasks_output') and isinstance(crew_kickoff_results.tasks_output, list):
            for task_output_obj in crew_kickoff_results.tasks_output:
                task_execution_details.append({
                    "task_description_summary": task_output_obj.task.description[:150] + "...",
                    "exported_output": task_output_obj.exported_output,
                })
        elif crew_kickoff_results is not None:
            task_execution_details.append(
                {"final_crew_output_raw": str(crew_kickoff_results)})

        flow_summary_payload = {
            "flow_name": "DataExplorationFlow", "status": "SUCESSO",
            "message": "Fluxo de exploração de dados concluído com sucesso.",
            "data_file_processed": data_file_path,
            "timestamp_completion": datetime.now().isoformat(),
            "outputs_gerados_paths": outputs_gerados,
            "task_execution_outputs_details": task_execution_details,
            "crew_usage_metrics": eda_crew.usage_metrics if hasattr(eda_crew, 'usage_metrics') else {}
        }

        summary_json_path = self.base_output_dir / \
            f"summary_data_exploration_run_{self.run_timestamp}.json"
        try:
            with open(summary_json_path, 'w', encoding='utf-8') as f:
                json.dump(flow_summary_payload, f, indent=4,
                          ensure_ascii=False, default=str)
            flow_logger.info(
                f"Resumo do DataExplorationFlow salvo em: {summary_json_path}")
            flow_summary_payload["summary_json_path"] = str(summary_json_path)
        except Exception as e_json:
            flow_logger.error(
                f"Erro ao salvar resumo JSON do DataExplorationFlow: {e_json}", exc_info=True)

        return flow_summary_payload


# if __name__ == '__main__':
#   ... (seu bloco de teste aqui, como já estava, lembre-se de importar e passar o analista_dados_agent)
