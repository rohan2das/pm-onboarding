# src/core/llm/factory.py
from typing import Optional
from .base import BaseLLMProvider
from .ollama_provider import OllamaProvider
from .gemini_provider import GeminiProvider
from .azure_provider import AzureOpenAIProvider

class LLMFactory:
    """
    Factory for creating modular LLM providers.
    Supports Local Ollama, Google Gemini Cloud, and Microsoft Azure OpenAI.
    """
    
    _providers = {
        "local": OllamaProvider,
        "ollama": OllamaProvider,
        "cloud": GeminiProvider,
        "gemini": GeminiProvider,
        "azure": AzureOpenAIProvider,
        "azure_openai": AzureOpenAIProvider,
        "azure-openai": AzureOpenAIProvider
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
        elif provider_class == AzureOpenAIProvider:
            return AzureOpenAIProvider(deployment_name=model_name or None)
            
        return provider_class()

    @classmethod
    def register_provider(cls, name: str, provider_class: type):
        cls._providers[name.lower().strip()] = provider_class

