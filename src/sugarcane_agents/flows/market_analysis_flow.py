import logging
import os  # os.path.join, os.path.exists, os.makedirs, os.path.basename, os.path.splitext
from datetime import datetime
from crewai import Agent, Crew, Process, Task  # Task importada para type hinting
from typing import Optional, Dict, Any, List
from textwrap import dedent  # Importar dedent
from pathlib import Path  # Importar pathlib

# Importar as INSTÂNCIAS dos agentes.
# É crucial que estes agentes já estejam configurados com todas as suas tools.
# (Os imports abaixo são exemplos, ajuste para os nomes corretos das suas variáveis de agente)
# from sugarcane_agents.agents.engenheiro_dados import engenheiro_dados_agent # Para data_simulator_agent
# from sugarcane_agents.agents.analista_dados import analista_dados_agent # Para market_analyzer_agent
# from sugarcane_agents.agents.agente_economico import agente_economico # Para economist_agent
# from sugarcane_agents.agents.cientista_dados import report_writer_agent # Para report_compiler_agent

# Importar a CLASSE que DEFINE as tarefas de análise de mercado
from sugarcane_agents.tasks.market_analysis_tasks import MarketAnalysisTasks

flow_logger = logging.getLogger(__name__)
if not flow_logger.handlers:  # Evitar adicionar handlers múltiplos
    flow_logger.addHandler(logging.StreamHandler())
    flow_logger.setLevel(logging.INFO)


class MarketAnalysisFlow:
    def __init__(self,
                 data_simulator_agent: Agent,
                 market_analyzer_agent: Agent,
                 economist_agent: Agent,
                 report_compiler_agent: Agent
                 ):
        """
        Inicializa o Flow de Análise de Mercado de Commodities (Açúcar e Etanol).

        Este fluxo pode operar com dados simulados ou com dados reais fornecidos via arquivos.
        Envolve simulação/carregamento de dados, análise de mercado (estatísticas, tendências,
        sazonalidade, projeções, notícias), geração de visualizações, interpretação econômica
        e compilação de um relatório final.

        Args:
            data_simulator_agent (Agent): Agente responsável por simular dados de mercado.
                                          Deve possuir a 'market_data_simulator_tool'.
            market_analyzer_agent (Agent): Agente para realizar as análises de dados de mercado e gerar plots.
                                           Deve possuir 'market_analysis_tool' e 'market_plotting_tool'.
            economist_agent (Agent): O Agente Econômico para interpretar os resultados da análise
                                     e fornecer recomendações estratégicas.
            report_compiler_agent (Agent): Agente para compilar todas as informações em um relatório final.
                                           Deve possuir 'markdown_saver_tool' e outras ferramentas de salvamento se necessário.
        """
        self.data_simulator_agent = data_simulator_agent
        self.market_analyzer_agent = market_analyzer_agent
        self.economist_agent = economist_agent
        self.report_compiler_agent = report_compiler_agent

        self.tasks_definitions = MarketAnalysisTasks()

        self.run_timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.base_output_dir = Path(
            f"data/relatorios/market_analysis_run_{self.run_timestamp}")
        self.base_output_dir.mkdir(parents=True, exist_ok=True)

        # Subdiretórios específicos para este flow
        self.plots_subdir = self.base_output_dir / "visualizacoes_mercado"
        self.plots_subdir.mkdir(parents=True, exist_ok=True)
        self.data_subdir = self.base_output_dir / \
            "dados_mercado_gerados"  # Para CSVs e JSON de análise
        self.data_subdir.mkdir(parents=True, exist_ok=True)

        flow_logger.info(
            f"MarketAnalysisFlow inicializado. Outputs serão salvos em subdiretórios de: {self.base_output_dir}")

    def run(self,
            use_simulated_data: bool = True,
            # Usado se use_simulated_data=False
            input_data_path_precos: Optional[str] = None,
            # Usado se use_simulated_data=False
            input_data_path_noticias: Optional[str] = None,
            num_dias_simulacao: int = 730,
            num_dias_projecao: int = 90,
            # Parâmetro para a task de interpretação do economista
            pergunta_estrategica_para_economista: str = (
                "Com base na análise de mercado completa (incluindo estatísticas, tendências, "
                "sazonalidade, notícias, correlações e projeções de preços para os próximos "
                # Placeholder para {dias_projecao}
                "{dias_projecao} dias), qual seria a estratégia de comercialização ou produção "
                "mais vantajosa para a usina nos próximos meses em relação ao mix Açúcar vs. Etanol? "
                "Forneça uma justificativa concisa e recomendações."
            )
            ) -> Dict[str, Any]:  # Padronizando o retorno para dicionário
        """
        Executa o pipeline completo de Análise de Mercado.
        """
        flow_logger.info(
            f"Iniciando MarketAnalysisFlow. Usar dados simulados: {use_simulated_data}. Projeção para {num_dias_projecao} dias.")

        flow_tasks: List[Task] = []

        # Contexto que conterá os dados de mercado (sejam eles simulados ou paths para dados reais)
        # A task de análise precisará saber como lidar com este contexto.
        context_dados_mercado: Any = None

        if use_simulated_data:
            task_simulacao = self.tasks_definitions.simular_dados_de_mercado(
                agent=self.data_simulator_agent,
                num_dias_historico=num_dias_simulacao
            )
            flow_tasks.append(task_simulacao)
            # O output da simulação (um dict com DataFrames/List[Dict])
            context_dados_mercado = task_simulacao
            flow_logger.info(
                "Task de simulação de dados de mercado adicionada.")
        elif input_data_path_precos and Path(input_data_path_precos).is_file():
            flow_logger.info(
                f"Usando dados de mercado reais. Preços: '{input_data_path_precos}', Notícias: '{input_data_path_noticias if input_data_path_noticias else 'N/A'}'")
            # Prepara um contexto que a task de análise possa entender como "dados reais a serem carregados"
            context_dados_mercado = {
                "tipo_dados": "paths_arquivos_reais",
                "path_precos": input_data_path_precos,
                "path_noticias": input_data_path_noticias  # Pode ser None
            }
            # Não adicionamos uma task explícita aqui, pois a task_analise_mercado será instruída a carregar.
        else:
            msg = "Erro Crítico: Fonte de dados de mercado (simulados ou caminhos de arquivos reais) não especificada ou inválida."
            flow_logger.error(msg)
            return {"status": "erro_fonte_dados", "message": msg}

        # Task 2: Analisar Dados de Mercado
        # Esta task precisa receber o output da simulação OU os paths dos arquivos reais.
        # A MarketAnalysisTasks.realizar_analise_de_mercado deve ser robusta para isso.
        task_analise = self.tasks_definitions.realizar_analise_de_mercado(
            agent=self.market_analyzer_agent,
            # Contexto apenas se dados foram simulados
            context_tasks=[
                context_dados_mercado] if use_simulated_data else None,
            # Se não simulado, a task precisa dos paths. Vamos passar explicitamente para a definição da task.
            input_precos_path_ou_dados=input_data_path_precos if not use_simulated_data else None,
            input_noticias_path_ou_dados=input_data_path_noticias if not use_simulated_data else None,
            dias_para_projecao=num_dias_projecao
        )
        flow_tasks.append(task_analise)
        flow_logger.info("Task de análise de dados de mercado adicionada.")

        # Task 3: Gerar Visualizações de Mercado
        task_visualizacoes = self.tasks_definitions.gerar_visualizacoes_de_mercado(
            agent=self.market_analyzer_agent,
            # Passa o caminho como string
            output_dir_plots=str(self.plots_subdir),
            context_tasks=[
                # Fornece os dados de preços (simulados ou a serem carregados)
                context_dados_mercado,
                task_analise           # Fornece os resultados_analise_mercado
            ],
            input_precos_path_ou_dados=input_data_path_precos if not use_simulated_data else None
        )
        flow_tasks.append(task_visualizacoes)
        flow_logger.info(
            "Task de geração de visualizações de mercado adicionada.")

        # Task 4: Interpretação e Recomendação do Economista
        # Formata a pergunta estratégica com o número de dias de projeção
        pergunta_formatada_economista = pergunta_estrategica_para_economista.format(
            dias_projecao=num_dias_projecao)
        task_interpretacao = self.tasks_definitions.interpretar_analise_mercado_e_recomendar(
            agent=self.economist_agent,
            # Economista usa análise e plots
            context_tasks=[task_analise, task_visualizacoes],
            pergunta_chave_estrategica=pergunta_formatada_economista
        )
        flow_tasks.append(task_interpretacao)
        flow_logger.info(
            "Task de interpretação e recomendação do economista adicionada.")

        # Task 5: Compilar Relatório Final e Salvar Artefatos
        path_relatorio_md = str(
            self.base_output_dir / f"relatorio_analise_mercado_{self.run_timestamp}.md")
        path_analise_json = str(
            self.data_subdir / f"resultados_analise_mercado_{self.run_timestamp}.json")
        # Path para os dados de preços (sejam simulados ou o original usado) para referência
        path_dados_precos_usados_csv = str(
            self.data_subdir / f"dados_precos_usados_na_analise_{self.run_timestamp}.csv")

        task_relatorio = self.tasks_definitions.compilar_relatorio_mercado_completo(
            agent=self.report_compiler_agent,
            context_tasks=[
                context_dados_mercado,  # Dados brutos/simulados
                task_analise,          # Resultados da análise
                task_visualizacoes,    # Informações sobre os plots
                task_interpretacao     # Recomendações do economista
            ],
            output_markdown_path=path_relatorio_md,
            output_json_analysis_path=path_analise_json,
            # Para salvar os dados de preços usados
            output_csv_data_path=path_dados_precos_usados_csv,
            # A task de compilação precisa saber como extrair os DataFrames
            # dos outputs das tasks de simulação/carregamento para salvá-los.
        )
        flow_tasks.append(task_relatorio)
        flow_logger.info(
            "Task de compilação do relatório final de mercado adicionada.")

        # --- Criação e Execução da Crew ---
        agentes_envolvidos = list(set([
            self.data_simulator_agent, self.market_analyzer_agent,
            self.economist_agent, self.report_compiler_agent
        ]))

        market_analysis_crew = Crew(
            agents=agentes_envolvidos,
            tasks=flow_tasks,
            process=Process.sequential,
            verbose=2,
            memory=True
        )

        flow_logger.info(
            f"Iniciando a execução da Crew de Análise de Mercado com {len(flow_tasks)} tasks.")

        crew_execution_results = None
        try:
            crew_execution_results = market_analysis_crew.kickoff(
                inputs={})  # Inputs já estão nas tasks/contextos
            flow_logger.info(
                "Execução da Crew de Análise de Mercado concluída.")
            if market_analysis_crew.usage_metrics:
                flow_logger.info(
                    f"Métricas de uso da Crew: {market_analysis_crew.usage_metrics}")
        except Exception as e:
            flow_logger.error(
                f"Erro durante o kickoff da Crew: {e}", exc_info=True)
            return {"status": "ERRO_NA_CREW", "message": str(e), "diretorio_output_base": str(self.base_output_dir)}

        # Processamento do resultado final
        final_flow_output_dict = {}
        if hasattr(crew_execution_results, 'tasks_output') and isinstance(crew_execution_results.tasks_output, list) and crew_execution_results.tasks_output:
            last_task_output_obj = crew_execution_results.tasks_output[-1]
            if last_task_output_obj and hasattr(last_task_output_obj, 'exported_output'):
                final_flow_output_dict = last_task_output_obj.exported_output if isinstance(
                    last_task_output_obj.exported_output, dict) else {"raw_final_output": str(last_task_output_obj.exported_output)}
        elif crew_execution_results is not None:
            final_flow_output_dict = crew_execution_results if isinstance(
                crew_execution_results, dict) else {"raw_final_output": str(crew_execution_results)}

        return_status = final_flow_output_dict.get(
            "status", "SUCESSO_PARCIAL") if "erro" not in final_flow_output_dict.get("message", "").lower() else "ERRO_FLUXO"

        return_payload = {
            "status": return_status,
            "message": final_flow_output_dict.get("message", "Flow de análise de mercado concluído. Verifique os artefatos gerados."),
            "diretorio_output_base": str(self.base_output_dir),
            "relatorio_markdown_path": final_flow_output_dict.get("path_markdown_report", str(path_relatorio_md) if Path(path_relatorio_md).exists() else "Verifique logs"),
            "dados_precos_usados_path": final_flow_output_dict.get("path_dados_csv", str(path_dados_precos_usados_csv) if Path(path_dados_precos_usados_csv).exists() else "Verifique logs"),
            "analise_json_path": final_flow_output_dict.get("path_analise_json", str(path_analise_json) if Path(path_analise_json).exists() else "Verifique logs"),
            # Assumindo que task_relatorio ou task_visualizacoes retorna isso
            "plots_gerados_info": final_flow_output_dict.get("plots_info", "Verifique logs"),
            "metricas_crew": market_analysis_crew.usage_metrics if hasattr(market_analysis_crew, 'usage_metrics') else {},
            "detalhes_ultima_task": final_flow_output_dict
        }
        flow_logger.info(
            f"Resultado final do MarketAnalysisFlow: {return_payload}")
        return return_payload
