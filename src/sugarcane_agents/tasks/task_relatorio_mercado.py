# src/tasks/task_relatorio_mercado.py
from crewai import Task
from sugarcane_agents.agents.agente_economico import agente_economico
from src.sugarcane_agents.tools.market_tool_perplexity import MarketTool
from src.sugarcane_agents.tools.perplexity_web_search import PerplexityTool
# SmartMDReaderTool é uma ferramenta padrão do agente_economico.

# Instanciando as ferramentas que serão explicitamente passadas para a task.
market_tool = MarketTool()
perplexity_tool = PerplexityTool()

task_relatorio_mercado = Task(
    description=(
        "Gerar um relatório conciso sobre o mercado da commodity '${commodity_mercado}' (e.g., açúcar NY11, etanol hidratado CEPEA/ESALQ). "
        "O relatório deve focar em:\n"
        "1.  PREÇOS ATUAIS: Obter preços médios atuais (spot e, se possível, futuros de curto prazo) nos principais mercados de referência "
        "    para a '${commodity_mercado}' (e.g., NY11 para açúcar bruto, CEPEA/ESALQ para etanol hidratado no Brasil). "
        "    Utilizar a MarketTool primariamente. Se a MarketTool tiver limitações para obter dados específicos (como CEPEA/ESALQ spot), "
        "    complementar intensivamente com a PerplexityTool para buscar esses indicadores em fontes confiáveis (sites de notícias, consultorias, órgãos setoriais).\n"
        "2.  TENDÊNCIAS RECENTES: Analisar as principais tendências de alta, baixa ou estabilidade observadas nos preços da '${commodity_mercado}' "
        "    nos últimos 30 dias. Utilizar dados da MarketTool e informações contextuais da PerplexityTool.\n"
        "3.  PROJEÇÕES DE CURTO PRAZO E FATORES DE INFLUÊNCIA: Desenvolver projeções ou perspectivas para os próximos 7 a 15 dias. "
        "    Identificar e discutir os principais fatores contextuais (e.g., geopolítica, clima em regiões produtoras globais/locais, "
        "    políticas energéticas, safra, câmbio, relatórios de produção/estoque) que podem influenciar o mercado nesse período, "
        "    utilizando a PerplexityTool para buscar análises, notícias e opiniões de especialistas.\n"
        "4.  CONSULTA INTERNA (OPCIONAL): Se houver documentos internos relevantes sobre análises de mercado anteriores ou formatos padrão "
        "    de relatório na pasta 'docs/', o agente pode consultá-los brevemente usando sua SmartMDReaderTool para insights ou consistência.\n\n"
        "Instrução para o Agente: Seja objetivo e baseie suas afirmações em dados e fontes sempre que possível. "
        "Indique as fontes dos dados de preços."
    ),
    expected_output=(
        "## Relatório de Mercado Conciso\n\n"
        "**1. Commodity Analisada:** ${commodity_mercado}\n"
        "**2. Data do Relatório:** [Inserir a data atual no formato AAAA-MM-DD]\n\n"
        "### 3. Resumo dos Preços Atuais\n"
        "   - Preço Spot [Mercado de Referência 1]: [Valor] ([Unidade], Fonte: [Nome da Fonte/MarketTool])\n"
        "   - Preço Spot [Mercado de Referência 2, se aplicável]: [Valor] ([Unidade], Fonte: [Nome da Fonte/PerplexityTool])\n"
        "   - Preço Futuro [Vencimento Curto, se aplicável]: [Valor] ([Unidade], Fonte: [Nome da Fonte/MarketTool])\n\n"
        "### 4. Análise de Tendências Recentes (últimos 30 dias)\n"
        "   - [Discussão sobre as tendências observadas: alta, baixa, volatilidade. Mencionar percentuais de variação se relevantes e disponíveis.]\n"
        "   - [Principais fatores que impulsionaram essas tendências.]\n\n"
        "### 5. Projeções de Curto Prazo (próximos 7-15 dias) e Fatores de Influência\n"
        "   - Perspectiva: [Otimista, pessimista, neutra, volátil]\n"
        "   - [Discussão dos fatores que podem influenciar os preços no curto prazo (e.g., anúncios econômicos, relatórios de safra, clima, demanda, oferta, etc.).]\n"
        "   - [Faixa de preço esperada, se houver embasamento para tal, ou direção provável.]\n\n"
        "### 6. Breve Conclusão/Perspectiva Geral\n"
        "   - [Sumário da situação atual e das perspectivas de curto prazo para a '${commodity_mercado}'.]\n"
    ),
    agent=agente_economico,
    # SmartMDReaderTool é ferramenta padrão do agente.
    tools=[market_tool, perplexity_tool],
    async_execution=False,
    # Contexto exemplo:
    # inputs = {
    #     'commodity_mercado': "açúcar NY11" # Ticker para MarketTool (SB=F)
    # }
    # inputs = {
    #     'commodity_mercado': "etanol hidratado CEPEA/ESALQ" # Agente usará PerplexityTool mais intensamente
    # }
)
