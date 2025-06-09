from crewai import Crew, Process, CrewConfig

# Carregar agentes e tasks a partir dos arquivos YAML
config = CrewConfig.from_yaml('src/sugarcane_agents/config/')

# Definir a crew
crew = Crew(
    agents=[
        config.agents['gestor_agronomico'],
        config.agents['analista_dados'],
        config.agents['cientista_dados'],
        config.agents['engenheiro_dados'],
        config.agents['agente_economico'],
        config.agents['agronomo_perplexity'],
        config.agents['especialista_maquinas'],
        
    ],
    tasks=list(config.tasks.values()),  # Carrega todas as tasks definidas
    process=Process.hierarchical         # Hierarquia com gestor no comando
)
