import sys
import logging
import json
from pathlib import Path

# --- Importação dos Flows ---
# Importa as CLASSES dos fluxos que serão instanciadas.
from sugarcane_agents.flows.climate_data_preprocessing_flow import ClimateDataPreprocessingFlow
from sugarcane_agents.flows.data_preprocessing_flow import DataPreprocessingFlow
from sugarcane_agents.flows.data_exploration_flow import DataExplorationFlow
from sugarcane_agents.flows.market_analysis_flow import MarketAnalysisFlow
from sugarcane_agents.flows.maintenance_analysis_flow import MaintenanceAnalysisFlow
from sugarcane_agents.flows.pycaret_predictive_modeling_flow import PyCaretPredictiveModelingFlow
from sugarcane_agents.flows.technical_qa_flow import TechnicalQAFlow
from sugarcane_agents.flows.generate_faq_flow import GenerateFAQFlow
from sugarcane_agents.flows.viability_analysis_flow import ViabilityAnalysisFlow
from sugarcane_agents.flows.agronomic_recommendation_flow import AgronomicRecommendationFlow
# Se você o criou
from sugarcane_agents.flows.data_quality_and_cleaning_flow import DataQualityAndCleaningFlow
from sugarcane_agents.flows.model_interpretation_flow import ModelInterpretationFlow
from sugarcane_agents.flows.data_integration_flow import DataIntegrationFlow

# --- Importação das INSTÂNCIAS de Agentes ---
# Importa os agentes já configurados de seus respectivos módulos.
from sugarcane_agents.agents.engenheiro_dados import engenheiro_dados_agent
from sugarcane_agents.agents.analista_dados import analista_dados_agent
from sugarcane_agents.agents.cientista_dados import cientista_dados_agent, report_writer_agent
from sugarcane_agents.agents.especialista_maquinas import especialista_maquinas_agent
from sugarcane_agents.agents.agente_economico import agente_economico
from sugarcane_agents.agents.agronomo_perplexity import agronomo_perplexity_agent
# Importa a FUNÇÃO CRIADORA para o gestor, pois ele pode ser configurado com um LLM diferente.
from sugarcane_agents.agents.gestor_agronomico import criar_gestor_agronomico_agent

# Configuração do Logging Principal da Aplicação
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Logger específico para o main
main_logger = logging.getLogger(__name__)


def menu():
    """Exibe o menu principal e retorna a opção escolhida pelo usuário."""
    print("\n" + "="*50)
    print("🚀 MENU PRINCIPAL - SISTEMA DE AGENTES SUGAI".center(50))
    print("="*50)
    print("\n--- Pipelines de Preparação e Análise de Dados ---")
    print("1. Pré-processar Dados Climáticos")
    print("2. Pré-processar Dataset Principal de Talhões (Limpeza + Features)")
    print("3. Validar Qualidade e Limpar Dataset Principal")
    print("4. Análise Exploratória de Dados (EDA)")
    print("5. Integrar Dados Climáticos por Ciclo aos Talhões")

    print("\n--- Pipelines de Análise de Negócio e Especialistas ---")
    print("6. Análise de Mercado (Açúcar e Etanol)")
    print("7. Análise de Manutenção de Máquinas")
    print("8. Análise de Viabilidade de Nova Variedade")
    print("9. Obter Recomendação de Manejo Agronômico")

    print("\n--- Pipelines de Modelagem Preditiva ---")
    print("10. Treinar e Avaliar Modelo Preditivo (TCH/ATR)")
    print("11. Realizar Predições com Modelo Treinado")
    print("12. Interpretar Modelo Preditivo (Explicabilidade)")

    print("\n--- Pipelines de Gestão de Conhecimento ---")
    print("13. Consulta Técnica Especializada (Q&A Hierárquico)")
    print("14. Gerar/Completar Respostas do FAQ")

    print("\n0. Sair\n")
    return input("Digite o número da opção desejada: ")


def main():
    """Função principal que executa o loop do menu e dispara os fluxos."""

    # Instancia o gestor agronômico uma vez para ser usado nos flows que o necessitam.
    # O gestor é crucial para o processo hierárquico.
    gestor_agronomico = criar_gestor_agronomico_agent()

    # Cria o pool de todos os agentes disponíveis para o TechnicalQAFlow
    agents_pool = {
        "gestor_agronomico": gestor_agronomico,
        "engenheiro_dados": engenheiro_dados_agent,
        "cientista_dados": cientista_dados_agent,
        "analista_dados": analista_dados_agent,
        "especialista_maquinas": especialista_maquinas_agent,
        "agente_economico": agente_economico,
        "agronomo_perplexity": agronomo_perplexity_agent,
        "report_writer": report_writer_agent
    }

    while True:
        opcao = menu()

        if opcao == "1":
            print("\n🌦️ Executando Fluxo 1: Pré-processamento de Dados Climáticos...")
            flow = ClimateDataPreprocessingFlow(
                engenheiro_dados_agent=engenheiro_dados_agent,
                data_summary_agent=analista_dados_agent
            )
            result = flow.run(
                input_climate_file_path="data/raw/talhoes_matriz_clima.csv")
            print(json.dumps(result, indent=4, ensure_ascii=False, default=str))

        elif opcao == "2":
            print("\n🔧 Executando Fluxo 2: Pré-processamento do Dataset Principal...")
            flow = DataPreprocessingFlow(engenheiro_dados_agent)
            result = flow.run(
                input_raw_file_path="data/raw/talhoes_matriz_final_para_agentes.csv",
                # Exemplo de como adicionar a etapa de filtragem opcional no final
                filter_query_final="PRODUTIVIDADE_REALIZADA_TCH > 100"
            )
            print(json.dumps(result, indent=4, ensure_ascii=False, default=str))

        elif opcao == "3":
            print("\n✅ Executando Fluxo 3: Validação de Qualidade e Limpeza...")
            flow = DataQualityAndCleaningFlow(
                analyst_agent=analista_dados_agent,
                data_engineer_agent=engenheiro_dados_agent
            )
            result = flow.run(
                input_raw_file_path="data/raw/talhoes_matriz_final_para_agentes.csv")
            print(json.dumps(result, indent=4, ensure_ascii=False, default=str))

        elif opcao == "4":
            print("\n📊 Executando Fluxo 4: Análise Exploratória de Dados (EDA)...")
            flow = DataExplorationFlow(analista_dados_agent)
            # Use o caminho para o arquivo que foi limpo por um dos flows de pré-processamento
            path_para_eda = input(
                "Digite o caminho do CSV processado para a EDA (ex: data/processed/.../talhoes_limpos_final.csv): ")
            if not Path(path_para_eda).is_file():
                print(f"❌ ERRO: Arquivo não encontrado: {path_para_eda}")
                continue
            result = flow.run(data_file_path=path_para_eda,
                              analyses_to_run=None)  # Roda todas as análises
            print(json.dumps(result, indent=4, ensure_ascii=False, default=str))

        elif opcao == "5":
            print("\n🔗 Executando Fluxo 5: Integração de Dados Climáticos por Ciclo...")
            path_talhoes_limpo = input(
                "Digite o caminho do CSV dos talhões limpos: ")
            path_clima_original = input(
                "Digite o caminho do CSV do clima original: ")
            if not Path(path_talhoes_limpo).is_file() or not Path(path_clima_original).is_file():
                print(
                    f"❌ ERRO: Um ou ambos os arquivos de entrada não foram encontrados.")
                continue
            flow = DataIntegrationFlow(
                engenheiro_dados_agent_instance=engenheiro_dados_agent)
            result = flow.run(file_path_talhoes_limpo=path_talhoes_limpo,
                              file_path_clima_original=path_clima_original)
            print(json.dumps(result, indent=4, ensure_ascii=False, default=str))

        elif opcao == "6":
            print("\n📈 Executando Fluxo 6: Análise de Mercado...")
            flow = MarketAnalysisFlow(
                data_simulator_agent=engenheiro_dados_agent,
                # Analista é bom para análise de dados
                market_analyzer_agent=analista_dados_agent,
                economist_agent=agente_economico,
                report_compiler_agent=report_writer_agent
            )
            # Roda com dados simulados para demonstração
            result = flow.run(use_simulated_data=True)
            print(json.dumps(result, indent=4, ensure_ascii=False, default=str))

        elif opcao == "7":
            print("\n🛠️ Executando Fluxo 7: Análise de Manutenção...")
            flow = MaintenanceAnalysisFlow(
                data_simulator_agent=engenheiro_dados_agent,
                data_analyzer_agent=analista_dados_agent,
                machine_expert_agent=especialista_maquinas_agent,
                report_compiler_agent=report_writer_agent
            )
            # Roda com dados simulados para demonstração
            result = flow.run(use_simulated_data=True)
            print(json.dumps(result, indent=4, ensure_ascii=False, default=str))

        elif opcao == "8":
            print("\n🌱 Executando Fluxo 8: Análise de Viabilidade de Nova Variedade...")
            path_talhoes_processado = input(
                "Digite o caminho do CSV de talhões processado (com clima): ")
            if not Path(path_talhoes_processado).is_file():
                print(
                    f"❌ ERRO: Arquivo de dados não encontrado: {path_talhoes_processado}")
                continue
            nome_variedade = input(
                "Digite o nome da nova variedade a ser analisada (ex: 'CTC9001'): ")

            flow = ViabilityAnalysisFlow(
                agronomo_especialista=agronomo_perplexity_agent)
            result = flow.run(
                nome_nova_variedade=nome_variedade,
                file_path_principal_talhoes=path_talhoes_processado
            )
            print(json.dumps(result, indent=4, ensure_ascii=False, default=str))

        elif opcao == "9":
            print("\n📋 Executando Fluxo 9: Geração de Recomendação de Manejo...")
            contexto = input(
                "Descreva o contexto agronômico para a recomendação (ex: solo arenoso, variedade X, veranico):\n")

            flow = AgronomicRecommendationFlow(
                agronomo_especialista=agronomo_perplexity_agent)
            result = flow.run(contexto_agronomico=contexto)
            print(json.dumps(result, indent=4, ensure_ascii=False, default=str))

        elif opcao == "10":
            print("\n🤖 Executando Fluxo 10: Treinamento de Modelo Preditivo...")
            flow = PyCaretPredictiveModelingFlow(
                data_scientist_agent_instance=cientista_dados_agent,
                report_writing_agent_instance=report_writer_agent
            )
            path_modelagem = input(
                "Digite o caminho do dataset para modelagem (processado e integrado): ")
            if not Path(path_modelagem).is_file():
                print(f"❌ ERRO: Arquivo não encontrado: {path_modelagem}")
                continue
            target = input(
                "Qual a variável alvo para o modelo ('TCH' ou 'ATR')? ")
            if target.upper() not in ['TCH', 'ATR']:
                print("❌ ERRO: Variável alvo inválida.")
                continue

            result = flow.run_training_pipeline(
                input_processed_data_path=path_modelagem,
                target_column=target.upper(),  # Ex: 'PRODUTIVIDADE_REALIZADA_TCH'
                model_name_prefix=f"modelo_{target.lower()}"
            )
            print(json.dumps(result, indent=4, ensure_ascii=False, default=str))

        elif opcao == "11":
            print("\n🔮 Executando Fluxo 11: Realizar Predições com Modelo...")
            flow = PyCaretPredictiveModelingFlow(
                data_scientist_agent_instance=cientista_dados_agent,
                # Não é usado aqui, mas o __init__ espera
                report_writing_agent_instance=report_writer_agent
            )
            modelo_path = input(
                "Digite o caminho completo para o arquivo do modelo (.pkl): ")
            novos_dados_path = input(
                "Digite o caminho para o arquivo CSV com os novos dados para predição: ")
            if not Path(modelo_path).is_file() or not Path(novos_dados_path).is_file():
                print(f"❌ ERRO: Arquivo do modelo ou de novos dados não encontrado.")
                continue
            result = flow.run_prediction_pipeline(
                model_pipeline_path=modelo_path,
                new_data_csv_path=novos_dados_path
            )
            print(json.dumps(result, indent=4, ensure_ascii=False, default=str))

        elif opcao == "12":
            print("\n🧠 Executando Fluxo 12: Interpretação de Modelo Preditivo...")
            flow = ModelInterpretationFlow(
                data_scientist=cientista_dados_agent)
            modelo_path = input(
                "Digite o caminho completo para o arquivo do modelo (.pkl) a ser interpretado: ")
            tipo_modelo = input("Qual o tipo/alvo do modelo (ex: 'TCH')? ")
            dados_path = input(
                "Digite o caminho para o arquivo CSV com dados para interpretação: ")
            if not Path(modelo_path).is_file() or not Path(dados_path).is_file():
                print(f"❌ ERRO: Arquivo do modelo ou de dados não encontrado.")
                continue
            result = flow.run(
                modelo_a_interpretar_path=modelo_path,
                tipo_modelo_interpretar=tipo_modelo,
                file_path_dados_para_interpretacao=dados_path
            )
            print(json.dumps(result, indent=4, ensure_ascii=False, default=str))

        elif opcao == "13":
            print("\n❓ Executando Fluxo 13: Consulta Técnica Especializada (Q&A)...")
            flow = TechnicalQAFlow(agents_pool=agents_pool)
            pergunta = input("Digite sua pergunta técnica: ")
            categoria = input(
                "Digite a categoria da pergunta (ex: Agronômico, Mercado, Clima, Operacional, etc.): ")
            result = flow.run(pergunta=pergunta, categoria=categoria)
            print("\n--- Resposta da Equipe ---")
            # A resposta principal já é uma string formatada ou um dicionário com a chave 'resposta'
            if isinstance(result, dict) and 'resposta' in result:
                print(result['resposta'])
            else:
                print(result)

        elif opcao == "14":
            print("\n✍️ Executando Fluxo 14: Geração/Compleção de FAQ...")
            # Importações e instanciações locais para este flow específico
            from sugarcane_agents.tools.markdown_faq_reader_tool import markdown_faq_reader_tool
            tech_qa_flow_instance = TechnicalQAFlow(agents_pool=agents_pool)

            flow = GenerateFAQFlow(
                technical_qa_flow=tech_qa_flow_instance,
                faq_reader_tool_function=markdown_faq_reader_tool
            )
            result = flow.run(
                faq_markdown_file_path="docs/perguntas_setoriais.md")
            print(json.dumps(result, indent=4, ensure_ascii=False, default=str))

        elif opcao == "0":
            print("Encerrando o sistema de agentes... Até mais!")
            sys.exit()

        else:
            print("❌ Opção inválida, por favor, tente novamente.")


if __name__ == "__main__":
    # O arquivo run.py deve ser o ponto de entrada principal, que configura o sys.path
    # e então chama esta função main().
    main()
