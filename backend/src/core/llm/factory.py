# src/core/llm/factory.py
from typing import Optional
from .base import BaseLLMProvider
from .ollama_provider import OllamaProvider
from .gemini_provider import GeminiProvider

class LLMFactory:
    """
    Factory for creating modular LLM providers.
    Extendable for future providers (OpenAI, Anthropic, Custom endpoints, etc.).
    """
    
    _providers = {
        "local": OllamaProvider,
        "ollama": OllamaProvider,
        "cloud": GeminiProvider,
        "gemini": GeminiProvider
    }

    @classmethod
    def get_provider(cls, provider_type: str, model_name: Optional[str] = None) -> BaseLLMProvider:
        provider_key = provider_type.lower().strip()
        if provider_key not in cls._providers:
            raise ValueError(f"Unknown LLM provider: '{provider_type}'. Supported providers: {list(cls._providers.keys())}")
            
        provider_class = cls._providers[provider_key]
        
        if provider_class == OllamaProvider:
            return OllamaProvider(model_name=model_name or "llama3.1:8b")
        elif provider_class == GeminiProvider:
            return GeminiProvider(model_name=model_name or "gemini-2.5-flash")
            
        return provider_class()

    @classmethod
    def register_provider(cls, name: str, provider_class: type):
        cls._providers[name.lower().strip()] = provider_class
