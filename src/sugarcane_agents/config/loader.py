from crewai import Agent, CrewConfig

config = CrewConfig.from_yaml('src/sugarcane_agents/config/agents.yaml')
agents = config.agents
