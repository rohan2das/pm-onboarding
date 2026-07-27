# src/core/rag/vector_store.py
import logging
import uuid
from typing import List, Optional

import chromadb
from chromadb.utils import embedding_functions

logger = logging.getLogger(__name__)


class DocumentVectorStore:
    """
    Ephemeral (in-memory) vector store backed by ChromaDB.
    Each processing request creates a fresh collection, uses it for retrieval,
    and discards it when done. No persistent storage needed.

    Supports both Ollama embeddings (e.g. nomic-embed-text) and local SentenceTransformers,
    with automatic fallback if an engine or model fails.
    """

    def __init__(self, embedding_model: str = "nomic-embed-text", provider: str = "ollama"):
        self._client = chromadb.Client()  # Ephemeral in-memory client
        self._collection_name = f"sow_{uuid.uuid4().hex[:12]}"
        
        self._embedding_fn = None

        if provider.lower() == "ollama":
            # Sanitize embedding model name for Ollama
            model_to_use = embedding_model if not embedding_model.startswith("all-") else "nomic-embed-text"
            try:
                self._embedding_fn = embedding_functions.OllamaEmbeddingFunction(
                    url="http://localhost:11434/api/embeddings",
                    model_name=model_to_use
                )
                # Test call to verify Ollama model availability
                self._embedding_fn(["test connection"])
                logger.info(f"Initialized Ollama embedding function with model '{model_to_use}'")
            except Exception as e:
                logger.warning(f"Ollama embedding failed ('{model_to_use}'): {e}. Falling back to SentenceTransformer...")
                self._embedding_fn = None

        if self._embedding_fn is None:
            try:
                self._embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
                    model_name="all-MiniLM-L6-v2"
                )
                # Test call to verify SentenceTransformer model
                self._embedding_fn(["test connection"])
                logger.info("Initialized SentenceTransformer embedding function ('all-MiniLM-L6-v2')")
            except Exception as e:
                logger.warning(f"SentenceTransformer embedding failed ({e}). Falling back to DefaultEmbeddingFunction...")
                try:
                    self._embedding_fn = embedding_functions.DefaultEmbeddingFunction()
                except Exception as e2:
                    logger.error(f"Fallback embedding function failed: {e2}")
                    self._embedding_fn = None

        if self._embedding_fn is not None:
            self._collection = self._client.create_collection(
                name=self._collection_name,
                embedding_function=self._embedding_fn,
                metadata={"hnsw:space": "cosine"}
            )
        else:
            self._collection = self._client.create_collection(
                name=self._collection_name,
                metadata={"hnsw:space": "cosine"}
            )

        self._chunk_count = 0
        logger.info(f"Created ephemeral vector collection '{self._collection_name}'")

    def ingest(self, chunks: List[str]) -> int:
        """
        Embeds and stores document chunks into the ephemeral ChromaDB collection.

        Args:
            chunks: List of text chunks from the chunker.

        Returns:
            Number of chunks ingested.
        """
        if not chunks:
            logger.warning("No chunks to ingest.")
            return 0

        ids = [f"chunk_{i}" for i in range(len(chunks))]
        metadatas = [{"chunk_index": i} for i in range(len(chunks))]

        self._collection.add(
            documents=chunks,
            ids=ids,
            metadatas=metadatas
        )

        self._chunk_count = len(chunks)
        logger.info(f"Ingested {self._chunk_count} chunks into vector store")
        return self._chunk_count

    def query(self, query_text: str, top_k: int = 8) -> List[str]:
        """
        Retrieves the top-k most semantically relevant chunks for the given query.

        Args:
            query_text: Semantic search query (e.g. batch retrieval keywords).
            top_k: Number of chunks to retrieve.

        Returns:
            List of retrieved chunk texts, ordered by relevance.
        """
        if self._chunk_count == 0:
            logger.warning("Vector store is empty. No chunks to query.")
            return []

        effective_k = min(top_k, self._chunk_count)

        results = self._collection.query(
            query_texts=[query_text],
            n_results=effective_k
        )

        documents = results.get("documents", [[]])[0]
        logger.info(f"Retrieved {len(documents)} chunks for query: '{query_text[:60]}...'")
        return documents

    def cleanup(self):
        """
        Deletes the ephemeral collection to free memory.
        Should be called after processing is complete.
        """
        try:
            self._client.delete_collection(name=self._collection_name)
            logger.info(f"Cleaned up vector collection '{self._collection_name}'")
        except Exception as e:
            logger.warning(f"Cleanup warning: {e}")

    @property
    def chunk_count(self) -> int:
        return self._chunk_count
