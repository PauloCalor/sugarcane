# src/tasks/reporting_tasks.py
from crewai import Task, Agent
from textwrap import dedent
from typing import Dict, Any


class ReportingTasks:
    """
    Agrupa as definições de tarefas relacionadas à criação e salvamento
    de relatórios e outros artefatos de output.
    """

    def salvar_relatorio_markdown(self,
                                  agent: Agent,  # Agente com MarkdownSaverTool
                                  # Task que gerou o conteúdo
                                  context_tasks: list[Task],
                                  output_folder: str,
                                  filename_base: str,
                                  conteudo_para_salvar_key: str = "raw_output"  # Chave do output da task anterior
                                  ) -> Task:
        """
        Define uma Task para o agente salvar um conteúdo Markdown (recebido do contexto)
        em um arquivo .md.
        """
        return Task(
            description=dedent(f"""
                Sua tarefa final é pegar o conteúdo do relatório gerado pela tarefa anterior
                (disponível no contexto) e salvá-lo em um arquivo Markdown.

                **Instruções Detalhadas:**
                1.  Acesse o output da tarefa anterior no contexto. O conteúdo em texto/markdown
                    estará disponível neste output (geralmente é o resultado direto ou está numa chave
                    como '{conteudo_para_salvar_key}').
                2.  Utilize sua ferramenta 'Markdown Content Saver Tool' para salvar este conteúdo.
                3.  Configure a ferramenta com os seguintes parâmetros:
                    - markdown_content: (O conteúdo que você extraiu do contexto).
                    - output_folder: '{output_folder}'
                    - filename_base: '{filename_base}'

                O output desta tarefa DEVE SER o dicionário completo retornado pela 'Markdown Content Saver Tool'.
            """),
            expected_output=dedent(f"""
                Um dicionário Python estruturado, conforme retornado pela 'Markdown Content Saver Tool',
                confirmando o sucesso da operação de salvamento. O dicionário DEVE incluir:
                - 'status': "sucesso" ou um tipo de erro.
                - 'message': Mensagem descritiva da operação.
                - 'file_path': Caminho completo para o relatório Markdown salvo.
                
                Exemplo de output de sucesso:
                {{
                    "status": "sucesso",
                    "message": "Sucesso: Conteúdo Markdown salvo com sucesso em: {output_folder}/{filename_base}_timestamp.md",
                    "file_path": "{output_folder}/{filename_base}_timestamp.md"
                }}
            """),
            agent=agent,
            context=context_tasks
        )

    # Você poderia adicionar outras tasks de salvamento aqui, como 'salvar_csv', 'salvar_json', etc.
