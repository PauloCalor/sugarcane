# models/rag_index.py
import os
import json
import numpy as np
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime
import pickle

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("logs/rag_index.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("rag_index")


class DocumentChunk:
    """Representa um chunk de documento para indexação."""

    def __init__(self, text: str, metadata: Dict[str, Any], embedding: Optional[List[float]] = None):
        self.text = text
        self.metadata = metadata
        self.embedding = embedding


class RAGIndex:
    """Índice para Retrieval-Augmented Generation."""

    def __init__(self, index_path: str = "data/knowledge_base/index"):
        self.index_path = index_path
        self.documents = []
        self.embeddings = []
        self.metadata = []

        # Cria diretório se não existir
        os.makedirs(os.path.dirname(index_path), exist_ok=True)

        # Tenta carregar índice existente
        self._load_index()

    def _load_index(self):
        """Carrega o índice se existir."""
        index_file = f"{self.index_path}.pkl"

        if os.path.exists(index_file):
            try:
                logger.info(f"Carregando índice de {index_file}")
                with open(index_file, 'rb') as f:
                    data = pickle.load(f)
                    self.documents = data.get('documents', [])
                    self.embeddings = data.get('embeddings', [])
                    self.metadata = data.get('metadata', [])

                logger.info(
                    f"Índice carregado com {len(self.documents)} documentos")
            except Exception as e:
                logger.error(f"Erro ao carregar índice: {str(e)}")
                # Inicializa com listas vazias em caso de erro
                self.documents = []
                self.embeddings = []
                self.metadata = []

    def _save_index(self):
        """Salva o índice no disco."""
        index_file = f"{self.index_path}.pkl"

        try:
            logger.info(f"Salvando índice em {index_file}")
            with open(index_file, 'wb') as f:
                data = {
                    'documents': self.documents,
                    'embeddings': self.embeddings,
                    'metadata': self.metadata
                }
                pickle.dump(data, f)

            logger.info(f"Índice salvo com {len(self.documents)} documentos")
            return True
        except Exception as e:
            logger.error(f"Erro ao salvar índice: {str(e)}")
            return False

    def add_document(self, document: DocumentChunk):
        """Adiciona um documento ao índice."""
        # Em um ambiente real, calcularíamos o embedding aqui
        # Para esta implementação, usamos um embedding simulado se não fornecido
        if document.embedding is None:
            document.embedding = self._simulate_embedding(document.text)

        self.documents.append(document.text)
        self.embeddings.append(document.embedding)
        self.metadata.append(document.metadata)

        logger.info(
            f"Documento adicionado ao índice: {document.metadata.get('title', 'Sem título')}")

    def add_documents(self, documents: List[DocumentChunk]):
        """Adiciona múltiplos documentos ao índice."""
        for doc in documents:
            self.add_document(doc)

        # Salva o índice após adicionar todos os documentos
        self._save_index()

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Pesquisa documentos relevantes para a consulta."""
        if not self.documents:
            logger.warning("Índice vazio, nenhum documento para pesquisar")
            return []

        # Em um ambiente real, calcularíamos o embedding da consulta
        # e usaríamos similaridade de cosseno para encontrar documentos relevantes
        query_embedding = self._simulate_embedding(query)

        # Calcula similaridade (simulada)
        similarities = self._simulate_similarities(query_embedding)

        # Obtém os top_k documentos mais relevantes
        top_indices = np.argsort(similarities)[-top_k:][::-1]

        results = []
        for idx in top_indices:
            results.append({
                'text': self.documents[idx],
                'metadata': self.metadata[idx],
                'score': similarities[idx]
            })

        logger.info(
            f"Pesquisa por '{query}' retornou {len(results)} resultados")
        return results

    def _simulate_embedding(self, text: str) -> List[float]:
        """Simula o cálculo de embedding para um texto."""
        # Em um ambiente real, usaríamos um modelo de embedding
        # Esta é uma implementação simulada que gera um vetor aleatório
        # mas consistente para o mesmo texto

        # Usa o hash do texto como seed para gerar um embedding consistente
        np.random.seed(hash(text) % 2**32)

        # Gera um vetor de 128 dimensões
        embedding = np.random.normal(0, 1, 128).tolist()

        return embedding

    def _simulate_similarities(self, query_embedding: List[float]) -> List[float]:
        """Simula o cálculo de similaridades entre a consulta e os documentos."""
        # Em um ambiente real, calcularíamos a similaridade de cosseno
        # Esta é uma implementação simulada

        similarities = []
        for doc_embedding in self.embeddings:
            # Gera uma similaridade baseada em parte no embedding e em parte aleatória
            # para simular resultados mais realistas
            sim = np.random.uniform(0.5, 0.95)
            similarities.append(sim)

        return similarities

    def build_from_directory(self, directory: str, extensions: List[str] = ['.md', '.txt']):
        """Constrói o índice a partir de arquivos em um diretório."""
        logger.info(f"Construindo índice a partir de arquivos em {directory}")

        if not os.path.exists(directory):
            logger.error(f"Diretório {directory} não existe")
            return False

        documents = []

        # Percorre todos os arquivos no diretório
        for root, _, files in os.walk(directory):
            for file in files:
                # Verifica se a extensão do arquivo está na lista de extensões permitidas
                if any(file.endswith(ext) for ext in extensions):
                    file_path = os.path.join(root, file)

                    try:
                        # Lê o conteúdo do arquivo
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()

                        # Extrai metadados básicos
                        metadata = {
                            'title': os.path.splitext(file)[0],
                            'path': file_path,
                            'created': datetime.fromtimestamp(os.path.getctime(file_path)).isoformat(),
                            'modified': datetime.fromtimestamp(os.path.getmtime(file_path)).isoformat(),
                            'size': os.path.getsize(file_path)
                        }

                        # Divide o conteúdo em chunks (simplificado)
                        chunks = self._chunk_text(content)

                        # Adiciona cada chunk como um documento
                        for i, chunk in enumerate(chunks):
                            chunk_metadata = metadata.copy()
                            chunk_metadata['chunk_id'] = i
                            chunk_metadata['total_chunks'] = len(chunks)

                            documents.append(DocumentChunk(
                                text=chunk,
                                metadata=chunk_metadata
                            ))

                        logger.info(
                            f"Processado arquivo {file_path} em {len(chunks)} chunks")
                    except Exception as e:
                        logger.error(
                            f"Erro ao processar arquivo {file_path}: {str(e)}")

        # Adiciona todos os documentos ao índice
        self.add_documents(documents)

        logger.info(
            f"Índice construído com {len(self.documents)} chunks de documentos")
        return True

    def _chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Divide um texto em chunks com sobreposição."""
        chunks = []

        # Divide o texto em parágrafos
        paragraphs = text.split('\n\n')

        current_chunk = ""
        for paragraph in paragraphs:
            # Se adicionar o parágrafo exceder o tamanho do chunk, salva o chunk atual
            if len(current_chunk) + len(paragraph) > chunk_size and current_chunk:
                chunks.append(current_chunk)
                # Mantém uma sobreposição para contexto
                current_chunk = current_chunk[-overlap:] if overlap > 0 else ""

            # Adiciona o parágrafo ao chunk atual
            current_chunk += paragraph + "\n\n"

        # Adiciona o último chunk se não estiver vazio
        if current_chunk:
            chunks.append(current_chunk)

        return chunks


def build_knowledge_base(docs_dir: str = "docs", output_dir: str = "data/knowledge_base"):
    """Constrói a base de conhecimento a partir dos documentos."""
    logger.info(
        f"Iniciando construção da base de conhecimento de {docs_dir} para {output_dir}")

    # Cria diretório de saída se não existir
    os.makedirs(output_dir, exist_ok=True)

    # Cria o índice
    index = RAGIndex(index_path=os.path.join(output_dir, "index"))

    # Constrói o índice a partir do diretório de documentos
    success = index.build_from_directory(docs_dir)

    if success:
        logger.info("Base de conhecimento construída com sucesso")
        return index
    else:
        logger.error("Falha ao construir base de conhecimento")
        return None


if __name__ == "__main__":
    # Cria diretório de logs se não existir
    os.makedirs("logs", exist_ok=True)

    # Constrói a base de conhecimento
    index = build_knowledge_base()

    if index:
        # Testa a pesquisa
        results = index.search("produtividade cana-de-açúcar")

        print(f"Resultados da pesquisa por 'produtividade cana-de-açúcar':")
        for i, result in enumerate(results, 1):
            print(f"\n--- Resultado {i} (Score: {result['score']:.2f}) ---")
            print(f"Título: {result['metadata']['title']}")
            print(
                f"Chunk: {result['metadata']['chunk_id']+1}/{result['metadata']['total_chunks']}")
            print(f"\nTexto: {result['text'][:200]}...")
    else:
        print(
            "Falha ao construir base de conhecimento. Verifique os logs para mais detalhes.")
