import logging
import json
import os
from datetime import datetime
# Adicionado Optional e ajustado Union
from typing import Dict, Any, List, Union, Optional
from pathlib import Path  # Importar pathlib

# Ferramentas e Flows necessários
# A MarkdownFAQReaderTool deve ser uma função @tool
from sugarcane_agents.tools.markdown_faq_reader_tool import markdown_faq_reader_tool
# Importa a CLASSE do Flow, pois vamos instanciá-la
from sugarcane_agents.flows.technical_qa_flow import TechnicalQAFlow

# Configuração do logger para este flow
flow_logger = logging.getLogger(__name__)
if not flow_logger.handlers:  # Evitar adicionar handlers múltiplos
    flow_logger.addHandler(logging.StreamHandler())
    flow_logger.setLevel(logging.INFO)


class GenerateFAQFlow:
    def __init__(self,
                 technical_qa_flow: TechnicalQAFlow,  # Recebe uma instância do TechnicalQAFlow
                 # A faq_reader_tool é uma função @tool, não precisa ser instanciada aqui
                 # mas o flow precisa dela para operar. Se for sempre a mesma, pode ser
                 # importada diretamente no método run ou o método pode aceitá-la como argumento.
                 # Para consistência com a injeção de dependência, podemos passá-la aqui.
                 faq_reader_tool_function: callable = markdown_faq_reader_tool
                 ):
        """
        Inicializa o Flow de Geração e Processamento de FAQ.

        Args:
            technical_qa_flow (TechnicalQAFlow): Instância do Flow de Consulta Técnica,
                                                 já configurado com seu pool de agentes.
            faq_reader_tool_function (callable): A função da ferramenta markdown_faq_reader_tool.
                                                Default: a função importada.
        """
        self.technical_qa_flow = technical_qa_flow
        self.faq_reader_tool = faq_reader_tool_function  # Armazena a função da ferramenta
        flow_logger.info(
            f"GenerateFAQFlow inicializado com TechnicalQAFlow e {self.faq_reader_tool.__name__}.")

    def run(self,
            faq_markdown_file_path: str = "docs/perguntas_setoriais.md",  # Nome mais explícito
            output_json_file_path: Optional[str] = None,  # Nome mais explícito
            default_output_dir: str = "data/relatorios/faq/"  # Diretório de output padrão
            ) -> Dict[str, Any]:  # Padronizando o retorno para um dicionário
        """
        Orquestra a leitura de perguntas de um arquivo Markdown, a geração de respostas
        para aquelas que não possuem uma resposta original (utilizando o TechnicalQAFlow),
        e salva todas as perguntas e respostas (originais ou geradas) em um arquivo JSON.

        Args:
            faq_markdown_file_path (str): Caminho para o arquivo Markdown de FAQ.
                                        Default: "docs/perguntas_setoriais.md".
            output_json_file_path (Optional[str]): Caminho completo para salvar o arquivo JSON
                                                   com o FAQ processado. Se None, um nome de arquivo
                                                   com timestamp será gerado no 'default_output_dir'.
            default_output_dir (str): Diretório padrão para salvar o JSON se 'output_json_file_path'
                                      não especificar um diretório. Default: "data/relatorios/faq/".

        Returns:
            Dict[str, Any]: Um dicionário contendo:
                - "status" (str): "sucesso", "erro_leitura_faq", "erro_salvar_json", "aviso_sem_perguntas".
                - "message" (str): Mensagem descritiva.
                - "output_json_path" (Optional[str]): Caminho do arquivo JSON salvo.
                - "total_faqs_processados" (Optional[int]): Número de itens de FAQ processados.
                - "faqs_com_respostas_geradas" (Optional[int]): Número de FAQs para as quais uma resposta foi gerada.
        """

        # Define o caminho de output final para o JSON
        final_output_json_path_obj: Path
        if output_json_file_path:
            final_output_json_path_obj = Path(output_json_file_path)
        else:
            run_timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            final_output_json_path_obj = Path(
                default_output_dir) / f"faq_completo_gerado_{run_timestamp}.json"

        # Garante que o diretório de output exista
        final_output_json_path_obj.parent.mkdir(parents=True, exist_ok=True)
        final_output_json_str_path = str(final_output_json_path_obj)

        flow_logger.info(
            f"Iniciando geração de respostas do FAQ a partir de '{faq_markdown_file_path}'. Resultados serão salvos em '{final_output_json_str_path}'.")

        # 1. Ler FAQs do arquivo Markdown usando a ferramenta
        # A markdown_faq_reader_tool retorna Dict[str, Any] com status, message, faqs_extraidas
        resultado_leitura_faq = self.faq_reader_tool(
            file_path=faq_markdown_file_path)

        if resultado_leitura_faq.get("status") != "sucesso":
            error_msg = resultado_leitura_faq.get(
                "message", "Erro desconhecido ao ler o arquivo FAQ.")
            flow_logger.error(
                f"Falha ao carregar FAQs do Markdown: {error_msg}")
            return {"status": "erro_leitura_faq", "message": error_msg, "output_json_path": None}

        faq_items_from_md: List[Dict[str, Any]] = resultado_leitura_faq.get(
            "faqs_extraidas", [])

        if not faq_items_from_md:
            msg = f"Nenhuma pergunta e resposta formatada corretamente foi encontrada no arquivo Markdown: {faq_markdown_file_path}."
            flow_logger.warning(msg)
            # Salva um JSON indicando que nenhuma pergunta foi encontrada
            try:
                with open(final_output_json_str_path, 'w', encoding='utf-8') as f:
                    json.dump({"status": "aviso_sem_perguntas_no_arquivo",
                               "message": msg,
                               "processed_items": []}, f, indent=4, ensure_ascii=False)
                flow_logger.info(
                    f"Arquivo de FAQ indicando 'sem perguntas' salvo em: {final_output_json_str_path}")
                return {"status": "aviso_sem_perguntas_no_arquivo", "message": msg, "output_json_path": final_output_json_str_path, "total_faqs_processados": 0, "faqs_com_respostas_geradas": 0}
            except Exception as e_save_empty:
                flow_logger.error(
                    f"Erro ao salvar arquivo JSON de FAQ vazio: {e_save_empty}", exc_info=True)
                return {"status": "erro_salvar_json_vazio", "message": str(e_save_empty), "output_json_path": None}

        # 2. Processar cada item do FAQ
        faqs_com_respostas_processadas: List[Dict[str, Any]] = []
        total_faqs = len(faq_items_from_md)
        respostas_geradas_count = 0
        flow_logger.info(f"Total de {total_faqs} itens de FAQ para processar.")

        for i, faq_item in enumerate(faq_items_from_md):
            pergunta = faq_item.get(
                'pergunta', 'Pergunta não encontrada no item')
            # Default para 'Geral' se não especificado
            categoria = faq_item.get('categoria', 'Geral')
            # Garante que seja string
            resposta_original = str(faq_item.get(
                'resposta_original', '')).strip()

            flow_logger.info(
                f"Processando FAQ {i + 1}/{total_faqs}: '{pergunta[:60]}...' (Categoria: {categoria})")

            resposta_final_para_item = resposta_original
            foi_gerada_resposta = False
            status_geracao_resposta = "Utilizada resposta original"

            if not resposta_original:  # Se não há resposta original, tenta gerar uma
                flow_logger.info(
                    f"Resposta original para '{pergunta[:60]}...' está vazia. Solicitando geração via TechnicalQAFlow.")

                # O TechnicalQAFlow.run() retorna um dicionário com status, mensagem, resposta, etc.
                resultado_qa_dict = self.technical_qa_flow.run(
                    pergunta=pergunta, categoria=categoria)

                resposta_gerada_qa = None
                if isinstance(resultado_qa_dict, dict):
                    # ou a chave correta do output do TechnicalQAFlow
                    resposta_gerada_qa = resultado_qa_dict.get('answer')

                if resultado_qa_dict.get("status") == "SUCESSO" and isinstance(resposta_gerada_qa, str) and resposta_gerada_qa:
                    resposta_final_para_item = resposta_gerada_qa
                    foi_gerada_resposta = True
                    respostas_geradas_count += 1
                    status_geracao_resposta = "Gerada com sucesso pelo TechnicalQAFlow"
                    flow_logger.info(
                        f"Resposta gerada com sucesso para '{pergunta[:60]}...'.")
                else:
                    msg_erro_qa = "Não foi possível gerar uma resposta automaticamente via TechnicalQAFlow."
                    # Se houve uma 'resposta' mas era uma mensagem de erro do QA flow
                    if isinstance(resposta_gerada_qa, str):
                        msg_erro_qa += f" Detalhe do QA Flow: {resposta_gerada_qa}"
                    elif isinstance(resultado_qa_dict, dict):
                        msg_erro_qa += f" Detalhe do QA Flow: {resultado_qa_dict.get('message', 'Erro desconhecido do QA Flow.')}"

                    resposta_final_para_item = msg_erro_qa  # Armazena a mensagem de erro
                    status_geracao_resposta = "Falha na geração pelo TechnicalQAFlow"
                    flow_logger.warning(
                        f"Falha ao gerar resposta para '{pergunta[:60]}...'. {msg_erro_qa}")

            faqs_com_respostas_processadas.append({
                "pergunta": pergunta,
                "categoria": categoria,
                "resposta_original_markdown": resposta_original if resposta_original else "N/A",
                "resposta_foi_gerada_pelo_flow": foi_gerada_resposta,
                "status_geracao_resposta": status_geracao_resposta,
                "resposta_final_consolidada": resposta_final_para_item,
                "timestamp_processamento_faq_item": datetime.now().isoformat()
            })

        # 3. Salvar o compilado final de FAQs
        try:
            with open(final_output_json_str_path, 'w', encoding='utf-8') as f:
                json.dump(faqs_com_respostas_processadas, f,
                          indent=4, ensure_ascii=False, default=str)

            msg_sucesso_final = f"Compilado final de {len(faqs_com_respostas_processadas)} FAQs (originais e/ou geradas) salvo com sucesso em: {final_output_json_str_path}"
            flow_logger.info(msg_sucesso_final)
            return {
                "status": "sucesso",
                "message": msg_sucesso_final,
                "output_json_path": final_output_json_str_path,
                "total_faqs_processados": total_faqs,
                "faqs_com_respostas_geradas": respostas_geradas_count
            }
        except Exception as e_save_final:
            flow_logger.error(
                f"Erro crítico ao salvar o JSON compilado das FAQs: {e_save_final}", exc_info=True)
            # Retorna o path mesmo em erro de escrita
            return {"status": "erro_salvar_json_final", "message": str(e_save_final), "output_json_path": final_output_json_str_path}
