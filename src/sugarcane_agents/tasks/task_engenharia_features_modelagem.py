# src/tasks/task_estatisticas_correlacao_variaveis_chave.py (Renomeado e Refatorado)
from crewai import Task, Agent
from textwrap import dedent
from typing import List

# Tools que o agente (cientista_dados ou analista_dados) usará:
# from sugarcane_agents.tools.advanced_csv_tool import AdvancedCSVTool
# from sugarcane_agents.tools.descriptive_statistics_tool import DescriptiveStatisticsTool
# from sugarcane_agents.tools.correlation_analysis_tool import CorrelationAnalysisTool
# from sugarcane_agents.tools.smart_md_reader import SmartMDReaderTool
# from sugarcane_agents.tools.markdown_saver_tool import MarkdownSaverTool

def task_estatisticas_correlacao_variaveis_chave(
    agent: Agent,
    file_path_dataset: str,
    variaveis_chave: List[str],
    output_report_markdown_path: str,
    file_path_book_dados: str = "docs/book_dados.md" # Default path
) -> Task:
    
    calculo_tah_instrucao = ""
    tah_calculado_nome = "TAH_CALCULADO_PELA_TASK" # Nome padrão se precisar calcular
    
    # Verifica se TAH precisa ser calculado e se as colunas base existem
    needs_tah_calculation = False
    if any(vc.upper() == "TAH" or vc.upper() == "TAH_REALIZADO" or vc.upper() == "TAH_CALCULADO" for vc in variaveis_chave):
        # Tenta encontrar TCH e ATR nos nomes fornecidos (case-insensitive)
        tch_col = next((vc for vc in variaveis_chave if "TCH" in vc.upper()), None)
        atr_col = next((vc for vc in variaveis_chave if "ATR" in vc.upper()), None)
        
        if tch_col and atr_col:
            # Remove TAH da lista se for ser calculado, e adiciona o nome calculado
            variaveis_chave = [vc for vc in variaveis_chave if not ("TAH" in vc.upper())]
            if tah_calculado_nome not in variaveis_chave:
                 variaveis_chave.append(tah_calculado_nome)
            
            needs_tah_calculation = True
            calculo_tah_instrucao = (
                f"Atenção: A variável '{tah_calculado_nome}' será calculada nesta task como ({tch_col} * {atr_col}) / 1000, "
                f"antes de calcular estatísticas e correlações. Certifique-se que '{tch_col}' e '{atr_col}' "
                "estejam presentes e corretas no dataset."
            )
        else:
            calculo_tah_instrucao = (
                "Aviso: Uma variável TAH foi solicitada, mas as colunas base para seu cálculo "
                "('TCH_REALIZADO', 'ATR_REALIZADO') não foram claramente identificadas na lista de 'variaveis_chave' "
                "para cálculo interno. A análise para TAH dependerá de sua existência prévia no dataset."
            )
            
    variaveis_finais_str = ', '.join(variaveis_chave)

    description = dedent(f"""
        Analise o arquivo de dados localizado em '{file_path_dataset}'.
        Concentre sua análise nas seguintes variáveis chave: {variaveis_finais_str}.
        {calculo_tah_instrucao}

        **Passos da Análise:**
        1.  **Consulta ao Dicionário de Dados (SmartMDReaderTool):** Consulte '{file_path_book_dados}'
            para verificar unidades, definições e observações sobre as variáveis chave.
        2.  **Carregamento e Preparação de Dados (Agente):** Carregue o dataset. Se o cálculo de TAH for necessário
            (conforme instrução acima), execute-o e adicione a nova coluna ao DataFrame em memória.
        3.  **Cálculo de Estatísticas Descritivas (DescriptiveStatisticsTool):** Para cada uma das variáveis chave
            (incluindo TAH calculado, se aplicável), utilize a `DescriptiveStatisticsTool`.
            O output da tool (CSV salvo) deve ser referenciado ou seu conteúdo sumarizado no relatório final.
        4.  **Cálculo da Matriz de Correlação (CorrelationAnalysisTool):** Calcule a matriz de correlação de Pearson
            entre todas as variáveis chave (incluindo TAH calculado).
            O output da tool (CSV e imagem do heatmap salvos) deve ser referenciado ou seu conteúdo sumarizado.

        **Relatório Final (MarkdownSaverTool):**
        Consolide todos os resultados em um relatório Markdown, salvo em '{output_report_markdown_path}'. O relatório deve conter:
        - Seção "Estatísticas Descritivas": Tabela(s) claras para as variáveis chave.
        - Seção "Matriz de Correlação": Matriz formatada e breves comentários sobre correlações significativas (e.g., > |0.6|).
        - Referência aos caminhos dos arquivos CSV e do heatmap gerados pelas tools.
        Os resultados numéricos devem ter 2-3 casas decimais.
    """)
    
    return Task(
        description=description,
        expected_output=dedent(f"""
            O caminho para o relatório em Markdown salvo (em '{output_report_markdown_path}') e mensagens de confirmação
            das tools de estatísticas e correlação indicando onde seus respectivos artefatos (CSVs, imagens) foram salvos.
            O relatório Markdown deve conter:
            1. Tabela de Estatísticas Descritivas para {variaveis_finais_str}.
            2. Matriz de Correlação de Pearson para {variaveis_finais_str}.
            3. Comentários interpretativos sobre correlações.
            Exemplo de mensagem de retorno da task:
            "Relatório de estatísticas e correlações para variáveis chave salvo em {output_report_markdown_path}.
            Estatísticas descritivas salvas em [caminho_csv_stats].
            Matriz de correlação salva em [caminho_csv_corr] e heatmap em [caminho_img_heatmap]."
        """),
        agent=agent,
        async_execution=False
    )