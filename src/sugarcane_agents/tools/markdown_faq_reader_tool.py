# src/sugarcane_agents/tools/markdown_faq_reader_tool.py
import logging
from crewai.tools import tool
from typing import List, Dict, Any, Union
from pathlib import Path

tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("Markdown FAQ Reader Tool")
def markdown_faq_reader_tool(
    file_path: str = "docs/perguntas_setoriais.md"
) -> Dict[str, Any]:  # Retorno padronizado para Dict
    """
    Lê um arquivo Markdown estruturado contendo Perguntas Frequentes (FAQs) e extrai
    cada pergunta, sua categoria associada (se presente) e a resposta original.
    Assume-se que as perguntas são títulos de nível 2 (## Pergunta) e as categorias
    são marcadas com '**Categoria:** Categoria'. O texto subsequente é considerado
    a resposta original.

    Args:
        file_path (str): Caminho para o arquivo Markdown de FAQ.
                         Default: "docs/perguntas_setoriais.md".

    Returns:
        Union[List[Dict[str, Any]], Dict[str, str]]: 
            - Em caso de sucesso: Uma lista de dicionários, onde cada dicionário representa um item de FAQ
              e contém as chaves 'pergunta', 'categoria', e 'resposta_original'.
            - Em caso de erro: Um dicionário com 'status' e 'message'.
    """
    tool_logger.info(
        f"Iniciando leitura e parsing do arquivo FAQ Markdown de: {file_path}")

    input_file = Path(file_path)
    if not input_file.is_file():
        msg = f"Arquivo de FAQ não encontrado no caminho especificado: '{file_path}'."
        tool_logger.error(msg)
        return {"status": "erro_arquivo_nao_encontrado", "message": f"Erro Crítico: {msg}"}

    perguntas_extraidas: List[Dict[str, Any]] = []  # Nome mais descritivo

    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            conteudo = f.read()

        # Usar splitlines() para evitar problemas com '\r\n' e manter linhas vazias se necessário
        linhas = conteudo.splitlines()
        # Usar Optional[Dict] se preferir, e inicializar com None
        pergunta_atual: Dict[str, Any] = {}

        for linha_num, linha_raw in enumerate(linhas):
            linha = linha_raw.strip()  # Processar linha sem espaços em branco nas extremidades

            if linha.startswith('## '):  # Nova pergunta
                # Salva a pergunta anterior se ela existir e tiver conteúdo
                # Garante que 'pergunta' foi populada
                if pergunta_atual and pergunta_atual.get('pergunta'):
                    # Remove o último \n da resposta_original se existir
                    if 'resposta_original' in pergunta_atual:
                        pergunta_atual['resposta_original'] = pergunta_atual['resposta_original'].strip(
                        )
                    perguntas_extraidas.append(pergunta_atual)

                pergunta_atual = {
                    'pergunta': linha[3:].strip(),
                    'categoria': 'Geral',  # Default
                    'resposta_original': ''
                }
            elif linha.startswith('**Categoria:**') and pergunta_atual.get('pergunta'):
                pergunta_atual['categoria'] = linha.replace(
                    '**Categoria:**', '').strip()
            # Considerar linhas que não são vazias, não são cabeçalhos e não são categoria como parte da resposta
            elif pergunta_atual.get('pergunta') and linha and not linha.startswith('#'):
                # Adiciona a linha original (com seu espaçamento original se houver) + um \n
                # Evita adicionar múltiplos \n se já houver linhas em branco no original
                # Se já tem algo, adiciona \n antes
                if pergunta_atual['resposta_original']:
                    pergunta_atual['resposta_original'] += '\n' + linha_raw
                else:
                    pergunta_atual['resposta_original'] += linha_raw

        # Adiciona a última pergunta parseada, se houver
        if pergunta_atual and pergunta_atual.get('pergunta'):
            if 'resposta_original' in pergunta_atual:  # Garante que a chave exista
                pergunta_atual['resposta_original'] = pergunta_atual['resposta_original'].strip(
                )
            perguntas_extraidas.append(pergunta_atual)

        if not perguntas_extraidas:
            msg = f"Nenhuma pergunta e resposta formatada corretamente foi encontrada no arquivo: '{file_path}'. Verifique o formato do Markdown (## Pergunta, **Categoria:**, texto da resposta)."
            tool_logger.warning(msg)
            return {"status": "aviso_sem_faqs_parseados", "message": msg, "faqs_extraidas": []}

        tool_logger.info(
            f"Total de {len(perguntas_extraidas)} FAQs lidos e parseados do arquivo '{file_path}'.")
        return {"status": "sucesso", "message": "FAQs lidas com sucesso.", "faqs_extraidas": perguntas_extraidas}

    except Exception as e:
        tool_logger.error(
            f"Erro ao processar o arquivo FAQ '{file_path}': {e}", exc_info=True)
        return {"status": "erro_processamento_faq", "message": f"Erro Crítico ao processar arquivo FAQ: {str(e)}"}
