import os
import glob  # Usado para encontrar arquivos .md
import pickle  # Usado para salvar/carregar o mapeamento de documentos
import faiss  # Biblioteca para busca de similaridade eficiente
from typing import List, Optional, Dict, Any, Union  # Adicionado Dict, Any, Union
from dotenv import load_dotenv  # CORRETO!

from crewai.tools import tool  # CORRETO!
from sentence_transformers import SentenceTransformer  # Para gerar embeddings
# Para dividir textos longos
from langchain.text_splitter import RecursiveCharacterTextSplitter
# CORRETO: Usar langchain_openai para LLMs OpenAI
from langchain_openai import OpenAI, ChatOpenAI
# Renomeado para evitar conflito com faiss puro
from langchain_community.vectorstores import FAISS as LangchainFAISS
from langchain.schema import Document
from langchain.chains import RetrievalQA
import logging  # Adicionado para logging
import numpy as np  # Adicionado, pois embeddings pode ser numpy array
from pathlib import Path  # Adicionado para uso de Path

load_dotenv()

# Configuração do logger
tool_logger = logging.getLogger(__name__)
if not tool_logger.handlers:
    tool_logger.addHandler(logging.StreamHandler())
    tool_logger.setLevel(logging.INFO)


@tool("Agricultural RAG Consultation Tool")
def rag_tool(
    query: str,
    docs_dir: str = "docs",
    index_name: str = "sugarcane_docs_faiss",
    top_k: int = 3,
    embedding_model_name: str = "all-MiniLM-L6-v2",
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
    force_reindex: bool = False
) -> Dict[str, Any]:
    """
    Realiza uma consulta RAG (Retrieval Augmented Generation) sobre uma coleção de
    documentos agrícolas (arquivos .md) localizados no diretório especificado.
    Se um índice FAISS pré-construído não existir, ele será criado a partir dos documentos.
    A consulta do usuário é usada para buscar os chunks de texto mais relevantes,
    que são então passados como contexto para um LLM da OpenAI para gerar uma resposta final.

    Args:
        query (str): A pergunta ou tópico a ser pesquisado nos documentos.
        docs_dir (str): O diretório raiz contendo os arquivos Markdown (.md) e onde
                        os arquivos de índice FAISS ('{index_name}.index' e '{index_name}_mapping.pkl')
                        serão armazenados ou lidos. Default: "docs".
        index_name (str): Nome base para os arquivos de índice FAISS. Default: "sugarcane_docs_faiss".
        top_k (int): O número de documentos (chunks) mais relevantes a serem recuperados
                     da base vetorial para fornecer como contexto ao LLM. Default: 3.
        embedding_model_name (str): O nome do modelo SentenceTransformer a ser usado para
                                    gerar embeddings de texto. Default: "all-MiniLM-L6-v2".
        chunk_size (int): O tamanho máximo de cada chunk de texto ao dividir os documentos. Default: 1000.
        chunk_overlap (int): O número de caracteres de sobreposição entre chunks consecutivos. Default: 150.
        force_reindex (bool): Se True, força a reconstrução do índice FAISS mesmo que arquivos de
                              índice existentes sejam encontrados. Default: False.

    Returns:
        Dict[str, Any]: Um dicionário contendo:
            - "status" (str): "sucesso", "erro_configuracao", "erro_indexacao", "erro_qa".
            - "message" (str): Mensagem descritiva.
            - "query" (str): A pergunta original do usuário.
            - "answer" (Optional[str]): A resposta gerada pelo LLM.
            - "retrieved_sources" (Optional[List[Dict]]): Informações sobre os documentos/chunks recuperados.
    """
    tool_logger.info(
        f"Iniciando consulta RAG. Query: '{query[:50]}...', Diretório de Docs: '{docs_dir}', Forçar Reindex: {force_reindex}")

    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        msg = "Chave da API OpenAI (OPENAI_API_KEY) não configurada nas variáveis de ambiente."
        tool_logger.error(msg)
        return {"status": "erro_configuracao", "message": f"Erro Crítico: {msg}", "query": query, "answer": None, "retrieved_sources": None}

    try:
        # Caminhos para o índice e mapeamento
        # Adicionado index_name para permitir múltiplos índices no mesmo docs_dir se necessário
        faiss_index_path = Path(docs_dir) / f"{index_name}.index"
        doc_mapping_path = Path(docs_dir) / f"{index_name}_mapping.pkl"

        embedding_model = SentenceTransformer(embedding_model_name)
        # Usar ChatOpenAI para consistência com outros agentes, se preferir, ou manter OpenAI
        # llm = OpenAI(api_key=openai_api_key, temperature=0.3) # OpenAI é para modelos de completude legados
        llm = ChatOpenAI(model_name=os.getenv("OPENAI_MODEL_NAME", "gpt-3.5-turbo"),
                         api_key=openai_api_key,
                         temperature=0.3)

        doc_contents_for_langchain: List[Document] = []

        # Verificar se o índice já existe e não forçar reindexação
        if not force_reindex and faiss_index_path.exists() and doc_mapping_path.exists():
            tool_logger.info(
                f"Carregando índice FAISS existente de '{faiss_index_path}' e mapeamento de '{doc_mapping_path}'.")
            # O FAISS.from_documents espera os embeddings originais ou os documentos para re-embeddar.
            # Se você salvou os textos e metadados, pode recriar os Documentos Langchain.
            # Para usar um índice FAISS salvo diretamente com embeddings, a abordagem é um pouco diferente.
            # A forma mais simples com Langchain é recriar a partir dos Documentos se o índice não for carregável DIRETAMENTE pelo FAISS do Langchain.
            # No entanto, o FAISS do Langchain pode salvar/carregar todo o vector store.
            # Vamos seguir a lógica de construir/reconstruir se necessário.
            # A maneira como você estruturou (salvando 'doc_texts' com embeddings) é boa para um FAISS customizado,
            # mas para Langchain FAISS, é mais comum salvar/carregar o objeto FAISS do Langchain.

            # Recriando os Documentos Langchain a partir do doc_mapping salvo (que continha chunks e nomes de doc)
            # AVISO: O 'doc_texts' salvo anteriormente continha embeddings, não apenas texto.
            # Para Langchain FAISS, precisamos apenas dos textos e metadados.
            # A melhor abordagem aqui seria salvar o vector_store do Langchain diretamente.
            # Dado o código original, vou tentar reconstruir a partir dos textos,
            # mas idealmente o objeto LangchainFAISS.save_local / FAISS.load_local seria usado.

            # Se a lógica original era para um índice FAISS puro:
            # index = faiss.read_index(str(faiss_index_path)) # faiss.read_index espera string
            # with open(doc_mapping_path, "rb") as f:
            #     # Seu doc_mapping original salvava uma lista de dicts com 'doc_name', 'content', 'embedding'
            #     # Para Langchain, precisaríamos dos textos e metadados, e deixar o LangchainFAISS lidar com o índice.
            #     loaded_doc_chunks = pickle.load(f)
            # doc_contents_for_langchain = [Document(page_content=d["content"], metadata={"source": d["doc_name"]}) for d in loaded_doc_chunks]
            # vector_store = LangchainFAISS.from_documents(doc_contents_for_langchain, embedding_model)
            # tool_logger.info("Vector store FAISS recriado a partir de documentos e embeddings carregados.")

            # Abordagem mais simples e recomendada com Langchain: salvar/carregar o VectorStore
            try:
                vector_store = LangchainFAISS.load_local(
                    folder_path=docs_dir,
                    embeddings=embedding_model,
                    index_name=index_name,
                    # Necessário se você usou pickle com dados arbitrários
                    allow_dangerous_deserialization=True
                )
                tool_logger.info(
                    f"Vector Store FAISS carregado de '{docs_dir}' com nome de índice '{index_name}'.")
            except Exception as e_load_vs:
                tool_logger.warning(
                    f"Falha ao carregar VectorStore FAISS local: {e_load_vs}. Reconstruindo o índice...")
                force_reindex = True  # Força a reindexação se o carregamento falhar

        if force_reindex or not 'vector_store' in locals():  # Se forçou reindexação ou o carregamento falhou
            tool_logger.info(
                f"Construindo/Reconstruindo índice FAISS. Diretório de docs: '{docs_dir}'")
            raw_texts_with_source: List[Dict[str, str]] = []
            for file in Path(docs_dir).glob("**/*.md"):  # Usar pathlib para glob
                if file.is_file():
                    try:
                        with open(file, "r", encoding="utf-8") as f_content:
                            raw_texts_with_source.append(
                                {"source": file.name, "content": f_content.read()})
                    except Exception as e_read_file:
                        tool_logger.error(
                            f"Erro ao ler o arquivo {file}: {e_read_file}")
                        continue  # Pula para o próximo arquivo

            if not raw_texts_with_source:
                msg = f"Nenhum arquivo .md encontrado ou lido com sucesso em '{docs_dir}'."
                tool_logger.error(msg)
                return {"status": "erro_sem_documentos", "message": f"Erro Crítico: {msg}", "query": query, "answer": None, "retrieved_sources": None}

            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=chunk_size, chunk_overlap=chunk_overlap)

            all_doc_chunks: List[Document] = []
            for item in raw_texts_with_source:
                doc_source_name = item["source"]
                text_content = item["content"]
                split_chunks = text_splitter.split_text(text_content)
                for chunk_text in split_chunks:
                    all_doc_chunks.append(
                        Document(page_content=chunk_text, metadata={"source": doc_source_name}))

            if not all_doc_chunks:
                msg = "Nenhum chunk de texto foi gerado a partir dos documentos. Verifique o conteúdo dos arquivos."
                tool_logger.error(msg)
                return {"status": "erro_sem_chunks", "message": f"Erro Crítico: {msg}", "query": query, "answer": None, "retrieved_sources": None}

            tool_logger.info(
                f"Total de {len(all_doc_chunks)} chunks gerados. Criando embeddings e índice FAISS...")
            vector_store = LangchainFAISS.from_documents(
                all_doc_chunks, embedding_model)
            vector_store.save_local(
                folder_path=docs_dir, index_name=index_name)
            tool_logger.info(
                f"Índice FAISS e mapeamento salvos em '{docs_dir}' com nome de índice '{index_name}'.")

        # Criar cadeia RAG
        retriever = vector_store.as_retriever(search_kwargs={"k": top_k})

        # Usar RetrievalQA.from_chain_type é mais simples, mas create_stuff_documents_chain é mais moderno com LCEL
        # from langchain.chains.combine_documents import create_stuff_documents_chain
        # from langchain_core.prompts import ChatPromptTemplate
        # from langchain.chains import create_retrieval_chain

        # prompt_template_str = """Responda à pergunta do usuário baseando-se apenas no seguinte contexto:
        # <context>
        # {context}
        # </context>
        # Pergunta: {input}
        # Resposta concisa e factual:"""
        # prompt = ChatPromptTemplate.from_template(prompt_template_str)
        # qa_chain = create_stuff_documents_chain(llm, prompt)
        # rag_chain_lcel = create_retrieval_chain(retriever, qa_chain)
        # response_payload = rag_chain_lcel.invoke({"input": query})
        # resposta_llm = response_payload.get('answer', "Não foi possível gerar uma resposta.")
        # retrieved_docs_lcel = response_payload.get('context', [])

        # Usando RetrievalQA para manter a simplicidade do seu código original
        rag_chain = RetrievalQA.from_chain_type(
            llm=llm,
            retriever=retriever,
            # "stuff" é bom para um número pequeno de documentos (top_k)
            chain_type="stuff",
            return_source_documents=True,  # Para obter os documentos recuperados
            # input_key="query", # Default é 'query'
            # output_key="result" # Default é 'result'
        )

        tool_logger.info(
            f"Executando cadeia RAG com a query: '{query[:50]}...'")
        response_payload = rag_chain.invoke(
            {"query": query})  # .invoke para Langchain >0.1.0
        resposta_llm = response_payload.get(
            'result', "Não foi possível gerar uma resposta do LLM.").strip()
        retrieved_docs_langchain = response_payload.get('source_documents', [])

        retrieved_sources_info = []
        if retrieved_docs_langchain:
            for doc_ret in retrieved_docs_langchain:
                retrieved_sources_info.append({
                    "source_document_name": doc_ret.metadata.get("source", "Desconhecido"),
                    # Snippet do conteúdo
                    "retrieved_content_snippet": doc_ret.page_content[:200] + "..."
                })
        tool_logger.info("Consulta RAG concluída.")

        return {
            "status": "sucesso",
            "message": "Consulta RAG realizada com sucesso.",
            "query": query,
            "answer": resposta_llm,
            "retrieved_sources": retrieved_sources_info
        }

    except FileNotFoundError as fnf_err:  # Específico para o caso de docs_dir não existir no glob
        tool_logger.error(
            f"Erro de diretório de documentos não encontrado: {fnf_err}", exc_info=True)
        return {"status": "erro_diretorio_docs", "message": f"Erro Crítico: Diretório de documentos '{docs_dir}' não encontrado ou inacessível.", "query": query, "answer": None, "retrieved_sources": None}
    except Exception as e:
        tool_logger.error(
            f"Erro inesperado ao executar RAGTool: {e}", exc_info=True)
        return {"status": "erro_inesperado_rag", "message": f"Erro Crítico: {str(e)}", "query": query, "answer": None, "retrieved_sources": None}
