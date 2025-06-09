# src/tasks/task_gerar_estatisticas_dados.py
from crewai import Task, Agent  # Agent para type hinting
from textwrap import dedent


def gerar_estatisticas_task(agent: Agent, data_file_path: str, output_csv_path: str) -> Task:
    return Task(
        description=dedent(f"""
            Analise o conjunto de dados localizado em '{data_file_path}'.
            Sua principal responsabilidade é gerar estatísticas descritivas detalhadas para todas as variáveis numéricas presentes.
            As estatísticas devem incluir: contagem, média, desvio padrão, valor mínimo, percentis (25%, 50%, 75%), e valor máximo.
            Se possível, inclua também variância, assimetria (skewness) e curtose (kurtosis).
            Identifique e reporte a quantidade de valores ausentes (NaN) para cada coluna no dataset.
            Utilize a 'Descriptive Statistics Tool' para realizar esta análise.
            O resultado final deve ser salvo em um arquivo CSV.
        """),
        expected_output=dedent(f"""
            Um relatório conciso em formato string confirmando a conclusão da tarefa e o caminho onde
            a tabela CSV com as estatísticas descritivas completas foi salva.
            O arquivo CSV deve estar em '{output_csv_path}'.
            Exemplo da mensagem de retorno: "Estatísticas descritivas geradas e salvas com sucesso em {output_csv_path}"
        """),
        agent=agent,
        async_execution=False
    )
