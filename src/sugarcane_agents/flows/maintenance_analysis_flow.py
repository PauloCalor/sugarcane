# src/flows/maintenance_analysis_flow.py
import logging
import os
from datetime import datetime
from crewai import Agent, Crew, Process
from textwrap import dedent
from typing import Optional

# Importar a instância do agente especialista em máquinas
# Assegure-se que este agente esteja configurado com suas tools (ex: PerplexityTool, se aplicável)
# e com allow_delegation=True se ele for o manager e precisar delegar para si mesmo ou outros.
# from src.agents.especialista_maquinas import especialista_maquinas_agent

# Importar as definições das Tasks
from sugarcane_agents.tasks.maintenance_analysis_tasks import MaintenanceAnalysisTasks

# Importar as Tools (para referência ou se o Flow precisar instanciá-las para passar para Tasks/Agentes)
# from src.tools.maintenance_data_simulator_tool import MaintenanceDataSimulatorTool
# from src.tools.maintenance_analysis_tool import MaintenanceAnalysisTool
# from src.tools.maintenance_plotting_tool import MaintenancePlottingTool
# from src.tools.maintenance_data_saver_tool import MaintenanceDataSaverTool
# from src.tools.markdown_saver_tool import MarkdownSaverTool

flow_logger = logging.getLogger(__name__)


class MaintenanceAnalysisFlow:
    def __init__(self,
                 # Agente para simular dados (pode ser o Engenheiro de Dados)
                 data_simulator_agent: Agent,
                 # Agente para analisar e plotar (pode ser o Analista de Dados)
                 data_analyzer_agent: Agent,
                 machine_expert_agent: Agent,  # O Especialista em Máquinas
                 # Agente para compilar o relatório final (pode ser o Gestor ou Analista)
                 report_compiler_agent: Agent
                 ):
        """
        Inicializa o Flow de Análise de Manutenção.
        Args:
            data_simulator_agent: Agente responsável por simular dados (possui MaintenanceDataSimulatorTool).
            data_analyzer_agent: Agente para análises e plots (possui MaintenanceAnalysisTool, MaintenancePlottingTool).
            machine_expert_agent: Agente Especialista em Máquinas para recomendações.
            report_compiler_agent: Agente para compilar e salvar o relatório final 
                                   (possui MaintenanceDataSaverTool, MarkdownSaverTool).
        """
        self.data_simulator_agent = data_simulator_agent
        self.data_analyzer_agent = data_analyzer_agent
        self.machine_expert_agent = machine_expert_agent
        self.report_compiler_agent = report_compiler_agent

        self.tasks_definitions = MaintenanceAnalysisTasks()

        self.base_output_dir = f"data/relatorios/manutencao_completa_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        os.makedirs(self.base_output_dir, exist_ok=True)
        flow_logger.info(
            f"MaintenanceAnalysisFlow inicializado. Outputs em: {self.base_output_dir}")

    def run(self,
            simular_dados: bool = True,
            # Usado se simular_dados=False
            input_data_path: Optional[str] = None,
            num_maquinas_simulacao: int = 10,
            num_dias_historico_simulacao: int = 180
            ):
        flow_logger.info(
            f"Iniciando MaintenanceAnalysisFlow. Simular dados: {simular_dados}")

        # Lista de tasks a serem executadas
        flow_tasks = []

        # Task 1: Simular Dados (opcional) ou Usar Dados Existentes
        task_dados_manutencao = None
        if simular_dados:
            task_dados_manutencao = self.tasks_definitions.simular_dados_de_manutencao(
                agent=self.data_simulator_agent,  # Agente que tem a MaintenanceDataSimulatorTool
                num_maquinas=num_maquinas_simulacao,
                num_dias_historico=num_dias_historico_simulacao
            )
            flow_tasks.append(task_dados_manutencao)
            flow_logger.info("Task de simulação de dados adicionada ao flow.")
        elif input_data_path and os.path.exists(input_data_path):
            # Se não simular, o DataFrame precisa ser carregado.
            # Para este Flow, vamos assumir que a MaintenanceAnalysisTool pode receber um path ou DataFrame.
            # Se ela só recebe DataFrame, uma task anterior de carregamento seria necessária.
            # Por ora, a MaintenanceAnalysisTool pode ser adaptada para carregar se receber um path.
            flow_logger.info(
                f"Dados de manutenção serão carregados de: {input_data_path}")
            # A task de análise receberá o path e sua tool interna carregará os dados.
        else:
            flow_logger.error(
                "Dados de entrada não fornecidos e simulação desativada. Encerrando flow.")
            return {"status": "erro", "message": "Fonte de dados de manutenção não especificada ou inválida."}

        # Task 2: Analisar Dados de Manutenção
        # O output desta task (dicionário de análise) será o contexto para as próximas
        task_analise = self.tasks_definitions.analisar_dados_de_manutencao(
            agent=self.data_analyzer_agent,
            # Passa a task anterior como contexto
            context_dataframe_task=task_dados_manutencao if simular_dados else None
            # Se não simular, o agente/tool dentro de analisar_dados_de_manutencao precisará carregar do input_data_path
        )
        # Adicionar um input para o file_path se não for simulado.
        # A task de análise precisa saber de onde pegar os dados se não vierem da task de simulação.
        # A lógica de como o DataFrame chega na MaintenanceAnalysisTool precisa ser clara.
        # Ou a MaintenanceAnalysisTool aceita um path, ou o DataFrame é passado explicitamente.
        # Vamos assumir que o agente da task_analise é instruído a usar o input_data_path se context_dataframe_task for None.
        if not simular_dados:
            task_analise.description = dedent(f"""
                Carregue os dados de manutenção do arquivo '{input_data_path}' (use AdvancedCSVTool se necessário, ou sua tool interna de análise já deve carregar).
                Em seguida, utilize a 'Ferramenta de Análise de Dados de Manutenção' para realizar uma análise estatística
                completa dos dados. Isso deve incluir:
                - Estatísticas gerais de manutenção.
                - Análise de custos e tempo de inatividade por tipo de manutenção.
                - Análise de custos e tempo de inatividade por tipo de máquina.
                - Análise de frequência, custos e inatividade por componente afetado.
                - Análise temporal mensal de custos e quantidade de manutenções.
                - Identificação das top N máquinas mais problemáticas por custo e frequência.
                O output esperado é um dicionário estruturado contendo todos esses resultados analíticos.
            """) + task_analise.description  # Mantém o resto da descrição original

        flow_tasks.append(task_analise)
        flow_logger.info("Task de análise de dados de manutenção adicionada.")

        # Task 3: Gerar Visualizações
        dir_plots_manutencao = os.path.join(
            self.base_output_dir, "visualizacoes")
        task_visualizacoes = self.tasks_definitions.gerar_visualizacoes_de_manutencao(
            agent=self.data_analyzer_agent,
            output_dir_plots=dir_plots_manutencao,
            # Passar a task que fornece o DF
            context_dataframe_task=task_dados_manutencao if simular_dados else None,
            # Passar a task que fornece os resultados da análise
            context_analysis_results_task=task_analise
        )
        # Similar à task de análise, se os dados não são simulados, a tool de plotagem precisa do path.
        if not simular_dados:
            task_visualizacoes.description = dedent(f"""
                Carregue os dados de manutenção do arquivo '{input_data_path}' se necessário.
             """) + task_visualizacoes.description
        flow_tasks.append(task_visualizacoes)
        flow_logger.info(
            "Task de geração de visualizações de manutenção adicionada.")

        # Task 4: Consultar Especialista em Máquinas
        task_recomendacoes_especialista = self.tasks_definitions.consultar_especialista_para_recomendacoes(
            agent=self.machine_expert_agent,
            # Passa a task de análise como contexto
            context_analysis_results_task=task_analise,
            # Passa a task de plots como contexto
            context_plots_info_task=task_visualizacoes
        )
        flow_tasks.append(task_recomendacoes_especialista)
        flow_logger.info(
            "Task de consulta ao especialista em máquinas adicionada.")

        # Task 5: Compilar e Salvar Relatório Final
        task_relatorio_final = self.tasks_definitions.compilar_relatorio_final_manutencao(
            # Agente que tem MarkdownSaverTool e MaintenanceDataSaverTool
            agent=self.report_compiler_agent,
            output_dir_report=self.base_output_dir,
            context_simulated_data_task=task_dados_manutencao if simular_dados else None,
            context_file_data_path=input_data_path if not simular_dados else None,
            context_analysis_results_task=task_analise,
            context_plots_info_task=task_visualizacoes,
            context_expert_recommendations_task=task_recomendacoes_especialista
        )
        flow_tasks.append(task_relatorio_final)
        flow_logger.info(
            "Task de compilação do relatório final de manutenção adicionada.")

        # Configuração da Crew
        # O machine_expert_agent (Especialista de Máquinas) pode ser o manager se tiver allow_delegation=True,
        # e as tasks forem mais de alto nível para ele delegar para os outros (ou para si mesmo com tools específicas).
        # Ou podemos ter um Gestor_Projetos_IA como manager de todos os flows.
        # Para este flow específico, se o machine_expert_agent é o foco, ele pode ser o manager.

        # Se machine_expert_agent for o manager, as tasks devem ser direcionadas a ele,
        # e ele delega. Aqui, as tasks já estão direcionadas a agentes específicos.
        # Então, um Process.sequential com um 'agente líder' (como o Gestor Agronômico do projeto geral)
        # ou o 'report_compiler_agent' (se ele for o último a agir e consolidar) poderia ser uma opção.
        # Ou, se for um flow onde cada agente faz sua parte, Process.sequential é mais direto.
        # Dada a natureza das tasks, um processo sequencial onde os outputs são passados é o mais direto.

        agentes_envolvidos_no_flow = list(set([
            self.data_simulator_agent,
            self.data_analyzer_agent,
            self.machine_expert_agent,
            self.report_compiler_agent
        ]))

        maintenance_crew = Crew(
            agents=agentes_envolvidos_no_flow,
            tasks=flow_tasks,
            process=Process.sequential,  # Outputs de uma task alimentam a próxima via contexto
            verbose=2,
            # manager_llm= # Se usar Process.hierarchical sem manager_agent específico
            # memory=True # Se o flow como um todo precisa de memória compartilhada entre tasks
        )

        flow_logger.info(
            f"Iniciando a execução da Crew de Análise de Manutenção com {len(flow_tasks)} tasks e {len(agentes_envolvidos_no_flow)} agentes.")

        # Inputs para a primeira task, se necessário.
        # Se a primeira task for simular_dados, ela não precisa de inputs externos aqui.
        # Se for carregar dados, o input_data_path já está na descrição da task_analise.
        crew_inputs = {}
        if not simular_dados and input_data_path:
            # Se a primeira task efetiva for a de análise e ela espera um input no kickoff
            # para o caminho do arquivo, podemos passar aqui. No entanto, a descrição já contém o path.
            # A melhor forma é a task saber como obter o DataFrame (seja via simulação ou path).
            # Por ora, as tasks estão configuradas para pegar o path da descrição ou contexto.
            pass

        resultados_flow = None
        try:
            resultados_flow = maintenance_crew.kickoff(inputs=crew_inputs)
            flow_logger.info(
                "Execução da Crew de Análise de Manutenção concluída.")
            if maintenance_crew.usage_metrics:
                flow_logger.info(
                    f"Métricas de uso da Crew: {maintenance_crew.usage_metrics}")
        except Exception as e:
            flow_logger.error(
                f"Erro durante o kickoff da Crew de Análise de Manutenção: {e}", exc_info=True)
            return {"status": "erro_na_crew", "message": str(e), "timestamp": datetime.now().isoformat()}

        # O resultado final do flow será o output da última task (task_relatorio_final)
        if resultados_flow:
            # Se Process.sequential, resultados_flow é uma lista de TaskOutput.
            # O output da última task é o mais relevante como "resultado final" do flow.
            output_ultima_task = resultados_flow[-1].exported_output if isinstance(
                resultados_flow, list) and resultados_flow else resultados_flow
            return {
                "status": "sucesso",
                "message": "Flow de análise de manutenção concluído.",
                "diretorio_output_base": self.base_output_dir,
                # Output da task_compilar_relatorio_final_manutencao
                "resultado_final_flow": output_ultima_task,
                "metricas_crew": maintenance_crew.usage_metrics if hasattr(maintenance_crew, 'usage_metrics') else {}
            }
        else:
            return {"status": "concluido_sem_resultado_final_claro", "message": "Flow concluído, mas o resultado final não foi capturado adequadamente."}
