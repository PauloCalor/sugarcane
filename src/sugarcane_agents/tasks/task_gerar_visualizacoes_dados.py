# src/tasks/task_gerar_visualizacoes_dados.py
from crewai import Task, Agent
from textwrap import dedent
from typing import List, Dict  # Dict para parâmetros de plots


def gerar_visualizacoes_task(agent: Agent, data_file_path: str, plot_specs: List[Dict], output_base_dir: str) -> Task:
    # plot_specs: Lista de dicionários, cada um especificando um plot.
    # Ex: [{"plot_type": "histogram", "x_columns": ["TCH"]},
    #      {"plot_type": "boxplot", "category_columns": ["REGIAO"], "y_column": "ATR"},
    #      {"plot_type": "scatter", "x_columns": ["CHUVA_MM"], "y_column": "TCH"}]

    # Monta uma descrição mais dinâmica baseada nas especificações de plot
    plot_descriptions_str = "\n".join(
        [f"- Tipo: {spec.get('plot_type')}, Coluna(s) X: {spec.get('x_columns')}, Coluna Y: {spec.get('y_column', 'N/A')}, Categoria(s): {spec.get('category_columns', 'N/A')}" for spec in plot_specs])

    return Task(
        description=dedent(f"""
            Carregue o conjunto de dados de '{data_file_path}'.
            Sua tarefa é gerar um conjunto específico de visualizações gráficas para análise exploratória de dados.
            Utilize a 'Ferramenta de Geracao de Graficos Agricolas' (PlottingTool) para criar cada um dos gráficos especificados abaixo.
            Salve todas as imagens geradas na pasta base '{output_base_dir}'.
            Certifique-se de que os nomes dos arquivos sejam descritivos.

            Especificações dos Gráficos a serem gerados:
            {plot_descriptions_str}
        """),
        expected_output=dedent(f"""
            Uma mensagem de confirmação indicando que todos os gráficos solicitados foram gerados e salvos,
            listando os caminhos para cada arquivo de imagem salvo no diretório '{output_base_dir}'.
            Exemplo:
            "Visualizações geradas com sucesso. Arquivos salvos:
            - {output_base_dir}/histogram_TCH.png
            - {output_base_dir}/boxplot_ATR_por_REGIAO.png
            - {output_base_dir}/scatter_TCH_vs_CHUVA_MM.png"
        """),
        agent=agent,
        async_execution=False
    )
