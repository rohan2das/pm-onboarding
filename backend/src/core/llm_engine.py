# src/core/llm_engine.py
from typing import Dict, Any, Optional
from core.llm.factory import LLMFactory

def extract_project_data(document_text: str, provider: str = "local", model_name: Optional[str] = None) -> Dict[str, Any]:
    """
    Extracts structured JSON data using the modular LLM provider framework.
    Default provider is local Ollama.
    """
    llm = LLMFactory.get_provider(provider_type=provider, model_name=model_name)
    return llm.extract(document_text)