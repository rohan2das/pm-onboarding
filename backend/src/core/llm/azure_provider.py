# src/core/llm/azure_provider.py
import os
import json
import logging
from typing import Dict, Any, Type, Optional
from pydantic import BaseModel
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
from schema import MasterExcelTemplate
from config import settings
from .base import BaseLLMProvider

logger = logging.getLogger(__name__)


class AzureOpenAIProvider(BaseLLMProvider):
    """
    Modular Azure OpenAI LLM Provider for Enterprise Deployment.
    Uses official OpenAI SDK AzureOpenAI client with Pydantic structured output parsing.
    Fully plug-and-play: Gracefully validates credentials without crashing host application on startup.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        endpoint: Optional[str] = None,
        api_version: Optional[str] = None,
        deployment_name: Optional[str] = None
    ):
        self.api_key = api_key or settings.AZURE_OPENAI_API_KEY or os.environ.get("AZURE_OPENAI_API_KEY")
        self.endpoint = endpoint or settings.AZURE_OPENAI_ENDPOINT or os.environ.get("AZURE_OPENAI_ENDPOINT")
        self.api_version = api_version or settings.AZURE_OPENAI_API_VERSION or os.environ.get("AZURE_OPENAI_API_VERSION", "2024-08-01-preview")
        self.deployment_name = deployment_name or settings.AZURE_OPENAI_DEPLOYMENT_NAME or os.environ.get("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o")

        self._client = None

    def is_available(self) -> bool:
        """Returns True if Azure OpenAI API key and Endpoint are configured."""
        return bool(self.api_key and self.api_key.strip() and self.endpoint and self.endpoint.strip())

    def _get_client(self):
        """Lazy client instantiation to prevent startup errors if Azure keys are omitted."""
        if self._client is None:
            if not self.is_available():
                raise ValueError(
                    "Azure OpenAI configuration is incomplete. "
                    "Please specify 'AZURE_OPENAI_API_KEY' and 'AZURE_OPENAI_ENDPOINT' in your backend/.env file."
                )
            try:
                from openai import AzureOpenAI
                self._client = AzureOpenAI(
                    api_key=self.api_key,
                    api_version=self.api_version,
                    azure_endpoint=self.endpoint
                )
            except ImportError:
                raise RuntimeError("The 'openai' package is required for Azure OpenAI. Please run: pip install openai")
            except Exception as e:
                logger.error(f"Failed to initialize AzureOpenAI client: {e}")
                raise RuntimeError(f"Azure OpenAI client initialization error: {e}")
        return self._client

    def extract(self, document_text: str) -> Dict[str, Any]:
        """Single-pass extraction using Azure OpenAI."""
        client = self._get_client()

        prompt = f"""You are a meticulous Project Management Assistant. 
Extract the required tabular data to pre-fill our project tracking system from the provided document.
Return only explicitly stated or clearly implied information. If information is missing, leave the field null.

Document Text:
{document_text}"""

        logger.info(f"[Azure OpenAI] Sending document to deployment '{self.deployment_name}'...")

        try:
            response = client.beta.chat.completions.parse(
                model=self.deployment_name,
                messages=[
                    {"role": "system", "content": "You are a specialized AI assistant that parses project documentation into structured JSON data."},
                    {"role": "user", "content": prompt}
                ],
                response_format=MasterExcelTemplate,
                temperature=0.1
            )
            parsed_result = response.choices[0].message.parsed
            return parsed_result.model_dump()
        except Exception as e:
            logger.error(f"Failed single-pass extraction via Azure OpenAI ({self.deployment_name}): {e}")
            raise RuntimeError(f"Azure OpenAI extraction error: {str(e)}")

    def extract_batch(
        self,
        context_text: str,
        batch_schema_class: Type[BaseModel],
        batch_config: dict
    ) -> Dict[str, Any]:
        """
        RAG-based batched extraction via Azure OpenAI structured outputs.
        """
        client = self._get_client()
        batch_name = batch_config["batch_name"]
        sheet_names = ", ".join(batch_config["sheet_names"])

        prompt = f"""You are a meticulous Project Management Assistant extracting data for: {batch_name}.

Target Excel sheets: {sheet_names}

Instructions:
- Extract ONLY data relevant to the target sheets listed above.
- Return only explicitly stated or clearly implied information from the provided context.
- If a field's information is not found in the context, set it to null.
- Do NOT hallucinate or invent data that is not present in the context.

Relevant Document Context:
---
{context_text}
---

Extract the structured data now."""

        logger.info(f"[Azure OpenAI Batch] Extracting '{batch_name}' ({sheet_names}) via deployment '{self.deployment_name}'...")

        try:
            response = client.beta.chat.completions.parse(
                model=self.deployment_name,
                messages=[
                    {"role": "system", "content": "You extract structured data from project onboarding documents adhering strictly to the provided Pydantic schema."},
                    {"role": "user", "content": prompt}
                ],
                response_format=batch_schema_class,
                temperature=0.1
            )
            parsed_result = response.choices[0].message.parsed
            return parsed_result.model_dump()
        except Exception as e:
            logger.error(f"[Azure OpenAI Batch] Failed to extract '{batch_name}': {e}")
            raise RuntimeError(f"Azure OpenAI batch extraction error ({batch_name}): {str(e)}")
