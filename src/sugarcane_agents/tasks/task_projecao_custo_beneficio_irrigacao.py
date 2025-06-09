# src/tasks/task_projecao_custo_beneficio_irrigacao.py
from crewai import Task
from sugarcane_agents.agents.agente_economico import agente_economico
from src.sugarcane_agents.tools.perplexity_web_search import PerplexityTool
from src.sugarcane_agents.tools.market_tool_perplexity import MarketTool
from sugarcane_agents.tools.smart_md_reader import SmartMDReaderTool

# Instanciando as ferramentas
perplexity_tool = PerplexityTool()
market_tool = MarketTool()
smart_md_reader_tool = SmartMDReaderTool()

task_projecao_custo_beneficio_irrigacao = Task(
    description=(
        "Realizar uma análise de custo-benefício detalhada para a implementação de um sistema de irrigação "
        "(tipo '${tipo_irrigacao_proposto}', e.g., 'gotejamento subsuperficial' ou 'pivô central') "
        "em uma área de '${area_ha_irrigar}' hectares de talhões de sequeiro. "
        "Considerar produtividade atual de '${tch_sequeiro_atual}' TCH e ATR de '${atr_sequeiro_atual}', "
        "localizados em ambientes de produção com alto potencial ('${ambiente_producao_alvo}') e frequentemente limitados por déficit hídrico.\n"
        "A análise deve seguir um horizonte de '${horizonte_analise_anos}' anos.\n\n"
        "**Instrução Metodológica Principal:** O agente DEVE seguir rigorosamente a metodologia descrita no documento "
        "'docs/categorias/analise_custo_beneficio.md', utilizando a SmartMDReaderTool para consulta detalhada.\n\n"
        "Passos da Análise:\n"
        "1.  ESTIMATIVA DE CUSTOS (CAPEX & OPEX):\n"
        "    a.  Custo de Implantação (CAPEX): Pesquisar custos médios por hectare para o '${tipo_irrigacao_proposto}' usando a PerplexityTool, "
        "        priorizando o valor fornecido em '${custo_implantacao_por_ha}' se disponível. Detalhar os componentes do custo (equipamentos, instalação, etc.).\n"
        "    b.  Custo Operacional Anual (OPEX): Estimar custos com energia, água (se aplicável), manutenção, mão de obra. "
        "        Usar PerplexityTool para estimativas ou os valores de '${custo_operacional_anual_por_ha}' se fornecidos. Projetar anualmente.\n"
        "2.  ESTIMATIVA DE BENEFÍCIOS (GANHOS DE PRODUTIVIDADE E RECEITA):\n"
        "    a.  Ganho de Produtividade Agrícola: Pesquisar na literatura (via PerplexityTool) ou consultar documentos internos "
        "        ('docs/analises_hipoteses.md', 'docs/anotacoes_operacionais.md' via SmartMDReaderTool) o ganho esperado de TCH (percentual sobre '${tch_sequeiro_atual}') "
        "        e ATR (absoluto sobre '${atr_sequeiro_atual}') com a irrigação para o '${ambiente_producao_alvo}'. Priorizar os valores fornecidos em "
        "        '${ganho_tch_esperado_perc}' e '${ganho_atr_esperado_abs}' se disponíveis. Calcular TCH e ATR projetados com irrigação.\n"
        "    b.  Preços da Commodity: Obter os preços atuais e projeções de curto/médio prazo para '${commodity_principal_venda}' "
        "        (e.g., açúcar VHP, etanol hidratado) usando a MarketTool.\n"
        "    c.  Receita Incremental: Calcular a receita incremental anual. Explicitar e aplicar a fórmula de conversão de TCH/ATR para a "
        "        '${commodity_principal_venda}' (conforme orientação em 'analise_custo_beneficio.md').\n"
        "3.  CONSTRUÇÃO DO FLUXO de CAIXA PROJETADO:\n"
        "    a.  Com base na metodologia de 'analise_custo_beneficio.md', montar uma tabela detalhada do fluxo de caixa do projeto para cada ano "
        "        do '${horizonte_analise_anos}', incluindo: Investimento Inicial (Ano 0), Receitas Incrementais, Custos Operacionais Incrementais, "
        "        e o Fluxo de Caixa Livre do Projeto (ou o fluxo relevante conforme a metodologia da usina).\n"
        "4.  CÁLCULO DOS INDICADORES FINANCEIROS:\n"
        "    a.  Utilizando o fluxo de caixa projetado e uma taxa de desconto de '${taxa_desconto_anual_perc}'% a.a. (TMA), calcular:\n"
        "        i.  Valor Presente Líquido (VPL), seguindo a fórmula em 'analise_custo_beneficio.md'.\n"
        "        ii. Payback Simples.\n"
        "        iii.Payback Descontado.\n"
        "    b.  Tentar calcular a Taxa Interna de Retorno (TIR). Se o cálculo preciso da TIR for complexo para as capacidades atuais do LLM, "
        "        declarar essa limitação e focar a análise no VPL e Payback. Não inventar um valor para a TIR.\n"
        "5.  ANÁLISE DE PREMISSAS E CONCLUSÃO: Detalhar todas as premissas, fontes de informação, e os cálculos efetuados. "
        "    Fornecer uma conclusão sobre a viabilidade econômica do investimento.\n"
    ),
    expected_output=(
        "## Relatório Detalhado de Análise de Custo-Benefício para Implementação de Irrigação\n\n"
        "**Tipo de Irrigação Proposto:** ${tipo_irrigacao_proposto}\n"
        "**Área a Irrigar:** ${area_ha_irrigar} ha\n"
        "**Horizonte da Análise:** ${horizonte_analise_anos} anos\n"
        "**Taxa de Desconto (TMA):** ${taxa_desconto_anual_perc}% a.a.\n\n"
        "### 1. Resumo Executivo do Projeto\n"
        "   - Breve descrição do escopo do projeto de irrigação.\n"
        "   - Estimativa do Investimento Total (CAPEX).\n"
        "   - Principais conclusões da análise de viabilidade.\n\n"
        "### 2. Premissas da Análise\n"
        "   - **Custos de Implantação (CAPEX):** Detalhamento por componente, custo total, fonte das estimativas (pesquisa Perplexity, valor fornecido '${custo_implantacao_por_ha}').\n"
        "   - **Custos Operacionais Anuais (OPEX):** Detalhamento (energia, água, manutenção), custo anual por ha, fonte (pesquisa Perplexity, valor fornecido '${custo_operacional_anual_por_ha}').\n"
        "   - **Ganhos de Produtividade (TCH e ATR):**\n"
        "       - TCH Sequeiro Atual: ${tch_sequeiro_atual} ton/ha\n"
        "       - ATR Sequeiro Atual: ${atr_sequeiro_atual} kg/ton\n"
        "       - Ganho TCH Esperado: ${ganho_tch_esperado_perc * 100}% (ou valor pesquisado/documentado)\n"
        "       - Ganho ATR Esperado: ${ganho_atr_esperado_abs} kg/ton (ou valor pesquisado/documentado)\n"
        "       - TCH Irrigado Projetado: (Cálculo)\n"
        "       - ATR Irrigado Projetado: (Cálculo)\n"
        "       - Fonte das estimativas de ganho (pesquisa Perplexity, documentos internos, valores fornecidos).\n"
        "   - **Preços da Commodity ('${commodity_principal_venda}'):** Preço base utilizado, fonte (MarketTool), projeções consideradas (se houver).\n"
        "   - **Fórmula de Conversão para Receita:** Explicitação da fórmula usada para converter TCH e ATR em receita da '${commodity_principal_venda}'.\n"
        "   - Outras premissas relevantes (e.g., inflação, taxa de câmbio, se aplicável e detalhado na metodologia interna).\n\n"
        "### 3. Fluxo de Caixa Projetado (Anual)\n"
        "   | Ano | Investimento (CAPEX) | Receita Incremental | OPEX Incremental | Saldo do Ano (Fluxo de Caixa Livre) | Fluxo de Caixa Acumulado | Fluxo de Caixa Descontado | Fluxo de Caixa Descontado Acumulado |\n"
        "   |-----|----------------------|---------------------|------------------|-----------------------------------|--------------------------|---------------------------|-------------------------------------|\n"
        "   | 0   | (Valor)              | 0                   | 0                | (Valor)                           | (Valor)                  | (Valor)                   | (Valor)                             |\n"
        "   | 1   | 0                    | Valor               | Valor            | Valor                             | Valor                    | Valor                     | Valor                               |\n"
        "   | ... | ...                  | ...                 | ...              | ...                               | ...                      | ...                       | ...                                 |\n"
        "   | ${horizonte_analise_anos} | ...                  | ...                 | ...              | ...                               | ...                      | ...                       | ...                                 |\n\n"
        "### 4. Indicadores Financeiros de Viabilidade\n"
        "   - **Valor Presente Líquido (VPL):** R$ (Valor Calculado)\n"
        "   - **Payback Simples:** (Tempo Calculado) anos\n"
        "   - **Payback Descontado:** (Tempo Calculado) anos\n"
        "   - **Taxa Interna de Retorno (TIR):** (Valor Calculado, se possível, ou 'Não calculada devido à complexidade/necessidade de ferramenta específica. Análise focada em VPL e Payback.')\n"
        "   - Interpretação dos indicadores conforme metodologia da Usina.\n\n"
        "### 5. Análise de Sensibilidade (se realizada)\n"
        "   - Breve discussão sobre o impacto de variações nas principais premissas (e.g., +/- 10% no preço da commodity ou no ganho de TCH) sobre o VPL.\n\n"
        "### 6. Conclusão e Recomendação\n"
        "   - Parecer final sobre a viabilidade econômica do projeto de irrigação proposto, com base nos indicadores e premissas.\n"
        "   - Recomendações ou próximos passos sugeridos.\n"
    ),
    agent=agente_economico,
    tools=[perplexity_tool, market_tool, smart_md_reader_tool],
    async_execution=False,
    # Contexto exemplo (mantido para referência):
    # inputs = {
    #     'tipo_irrigacao_proposto': 'gotejamento',
    #     'area_ha_irrigar': 100,
    #     'tch_sequeiro_atual': 70,
    #     'atr_sequeiro_atual': 130,
    #     'ambiente_producao_alvo': 'B',
    #     'horizonte_analise_anos': 7,
    #     'custo_implantacao_por_ha': 15000, # R$
    #     'custo_operacional_anual_por_ha': 800, # R$
    #     'ganho_tch_esperado_perc': 0.30, # 30% de aumento
    #     'ganho_atr_esperado_abs': 5, # Aumento de 5kg/ton
    #     'commodity_principal_venda': 'açúcar VHP',
    #     'taxa_desconto_anual_perc': 10
    # }
)
