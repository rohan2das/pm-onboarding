# src/core/llm/base.py
from abc import ABC, abstractmethod
from typing import Dict, Any, Type
from pydantic import BaseModel


class BaseLLMProvider(ABC):
    """
    Abstract base class for all LLM extraction providers.
    Allows easy extension for new LLM engines (OpenAI, Anthropic, local models, etc.).
    """

    @abstractmethod
    def extract(self, document_text: str) -> Dict[str, Any]:
        """
        Extract structured project management data from document text (single-pass).
        Must return a dictionary matching MasterExcelTemplate structure.
        """
        pass

    @abstractmethod
    def extract_batch(
        self,
        context_text: str,
        batch_schema_class: Type[BaseModel],
        batch_config: dict
    ) -> Dict[str, Any]:
        """
        Extract structured data for a specific batch of sheets using RAG-retrieved context.

        Args:
            context_text: Concatenated relevant chunks retrieved from vector store.
            batch_schema_class: The Pydantic sub-schema for this batch (e.g. Batch1Schema).
            batch_config: The batch definition dict from EXTRACTION_BATCHES.

        Returns:
            Dictionary matching the batch's Pydantic schema structure.
        """
        pass
