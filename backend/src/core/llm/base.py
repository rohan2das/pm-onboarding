# src/core/llm/base.py
from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseLLMProvider(ABC):
    """
    Abstract base class for all LLM extraction providers.
    Allows easy extension for new LLM engines (OpenAI, Anthropic, local models, etc.).
    """

    @abstractmethod
    def extract(self, document_text: str) -> Dict[str, Any]:
        """
        Extract structured project management data from document text.
        Must return a dictionary matching MasterExcelTemplate structure.
        """
        pass
