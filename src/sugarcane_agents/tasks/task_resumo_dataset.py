# src/tasks/task_resumo_dataset.py (Novo arquivo)
from crewai import Task, Agent
from textwrap import dedent

# from sugarcane_agents.tools.advanced_csv_tool import AdvancedCSVTool


def task_gerar_resumo_dataset(
    agent: Agent,  # engenheiro_dados ou analista_dados
    file_path_dataset: str,
    output_report_markdown_path: str  # Onde salvar o resumo em MD
) -> Task:

    description = dedent(f"""
        Gere um resumo estrutural completo do dataset localizado em '{file_path_dataset}'.
        Utilize a operação 'get_summary' da 'AdvancedCSVTool'.
        O resumo deve incluir:
        - Nome do arquivo.
        - Dimensões (número de linhas e colunas).
        - Uso de memória (MB).
        - Nomes de todas as colunas.
        - Tipos de dados para cada coluna.
        - Contagem de valores ausentes para cada coluna que os possua.
        - Uma amostra das primeiras 5 linhas do dataset.
        
        Formate este resumo em um relatório Markdown e salve-o em '{output_report_markdown_path}'
        usando a 'MarkdownSaverTool'.
    """)

    return Task(
        description=description,
        expected_output=dedent(f"""
            O caminho para o relatório em Markdown salvo (em '{output_report_markdown_path}')
            contendo o resumo estrutural completo do dataset.
            Exemplo da mensagem de retorno da task:
            "Resumo do dataset salvo em {output_report_markdown_path}"
        """),
        agent=agent,
        # O agente deve ter AdvancedCSVTool e MarkdownSaverTool
        async_execution=False
    )
