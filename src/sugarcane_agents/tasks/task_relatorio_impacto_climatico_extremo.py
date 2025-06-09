# src/tasks/task_relatorio_impacto_climatico_extremo.py
from crewai import Task
from sugarcane_agents.agents.agronomo_perplexity import agronomo_perplexity
from sugarcane_agents.tools.smart_md_reader import SmartMDReaderTool
from src.sugarcane_agents.tools.perplexity_web_search import PerplexityTool

smart_md_reader_tool = SmartMDReaderTool()
perplexity_tool = PerplexityTool()

task_relatorio_impacto_climatico_extremo = Task(
    description=(
        "Elaborar um relatório técnico sobre os impactos esperados na produtividade (TCH) e qualidade (ATR) da cana-de-açúcar "
        "devido a um cenário climático extremo hipotético. O cenário será fornecido em '${cenario_climatico_extremo}' "
        "(e.g., 'veranico de 45 dias com temperaturas médias acima de 30°C durante a fase de máximo desenvolvimento vegetativo' ou "
        "'ocorrência de 3 noites consecutivas com geada e temperatura de -2°C durante a fase de maturação').\n"
        "Para construir o relatório:\n"
        # CORRIGIDO o caminho
        "1. Utilizar a documentação interna (especialmente 'docs/categorias/variaveis_climaticas_modelagem_cana.md', "
        "'docs/anotacoes_operacionais.md', e 'docs/analises_hipoteses.md') via SmartMDReaderTool para identificar "
        "vulnerabilidades conhecidas e impactos históricos de eventos similares na usina, incluindo faixas de perdas observadas.\n"
        "2. Utilizar a PerplexityTool para buscar na literatura científica e em fontes técnicas informações sobre os efeitos "
        "fisiológicos do evento climático descrito na cana-de-açúcar, estimativas de perdas de produtividade/qualidade "
        "(e.g., 'perda de X TCH por dia de condição Y', 'redução de Z% no TCH para geadas de -N°C'), "
        "e práticas de manejo para mitigação ou recuperação.\n"
        "3. Com base nas informações coletadas, se os documentos internos ou a literatura fornecerem faixas de perdas percentuais ou absolutas "
        "para eventos climaticamente análogos, tente aplicar essas estimativas ao cenário '${cenario_climatico_extremo}', "
        "justificando claramente a analogia, as fontes e as premissas da estimativa quantitativa. Caso contrário, foque na análise qualitativa.\n"
        "O relatório deve discutir os impactos detalhadamente e as possíveis medidas mitigatórias e/ou de recuperação, sendo específico sobre quando e como aplicá-las."
    ),
    expected_output=(
        "## Relatório Técnico: Impacto do Cenário Climático Extremo na Produção de Cana-de-Açúcar\n\n"
        "**Cenário Analisado:** ${cenario_climatico_extremo}\n\n"
        "### 1. Descrição Detalhada do Cenário Climático Extremo Fornecido\n"
        "   - Detalhes do evento, duração, intensidade, fase fenológica da cultura afetada (se inferível ou parte do cenário).\n\n"
        "### 2. Análise dos Impactos Fisiológicos Esperados na Cultura da Cana-de-Açúcar\n"
        "   - Discussão dos efeitos diretos do evento climático (e.g., estresse hídrico, dano por geada, choque térmico) sobre os processos fisiológicos da planta (fotossíntese, crescimento, acúmulo de sacarose).\n"
        "   - Referências a estudos científicos e observações da documentação interna.\n\n"
        "### 3. Estimativa do Impacto Potencial em TCH (Toneladas de Cana por Hectare) e ATR (Açúcares Totais Recuperáveis)\n"
        "   - **Análise Qualitativa:** Descrição da direção e magnitude esperada do impacto (e.g., 'redução significativa de TCH', 'ligeira alteração no ATR inicialmente, com risco de queda se a colheita atrasar').\n"
        "   - **Análise Quantitativa (se suportada por fontes):**\n"
        "       - Estimativa da faixa de redução de TCH (e.g., X a Y ton/ha, ou A a B %).\n"
        "       - Estimativa da faixa de alteração de ATR (e.g., +/- C a D kg/ton).\n"
        "       - Justificativa clara para as estimativas quantitativas, citando as fontes (internas ou externas) e as premissas utilizadas para a extrapolação ao cenário atual.\n\n"
        "### 4. Recomendações de Práticas de Manejo\n"
        "   - **Medidas Mitigatórias (Preventivas/Durante o Evento):**\n"
        "       - Ações que poderiam ser tomadas se o evento fosse previsto com antecedência (e.g., planejamento de irrigação de salvação, aplicação de protetores).\n"
        "       - Ações durante o evento, se aplicável.\n"
        "   - **Medidas de Recuperação da Lavoura (Pós-Evento):**\n"
        "       - Práticas de manejo para ajudar na recuperação da lavoura após o evento (e.g., adubação específica, manejo de irrigação para recuperação, replantio em casos extremos, ajuste no ponto de colheita).\n"
        "   - Considerar a especificidade das medidas para diferentes intensidades do evento ou fases da cultura.\n\n"
        "### 5. Referências Consultadas\n"
        "   - Lista dos documentos internos da usina consultados (via SmartMDReaderTool).\n"
        "   - Principais artigos, estudos ou fontes técnicas identificadas pela PerplexityTool (com links, se possível, ou citações formais).\n"
    ),
    agent=agronomo_perplexity,
    tools=[smart_md_reader_tool, perplexity_tool],
    async_execution=False,
    # Contexto exemplo:
    # context = {'cenario_climatico_extremo': 'Veranico de 60 dias com temperaturas médias diurnas de 32°C e noturnas de 20°C, sem precipitação, ocorrendo durante a fase de perfilhamento e início do desenvolvimento vegetativo em cana planta.'}
)
