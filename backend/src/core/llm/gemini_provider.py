# src/core/llm/gemini_provider.py
import os
import json
import logging
from typing import Dict, Any, Type
from pydantic import BaseModel
from google import genai
from .base import BaseLLMProvider
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
from schema import MasterExcelTemplate

from config import settings

logger = logging.getLogger(__name__)


class GeminiProvider(BaseLLMProvider):
    def __init__(self, api_key: str = None, model_name: str = "gemini-2.5-flash"):
        raw_key = api_key or getattr(settings, "GEMINI_API_KEY", None) or os.environ.get("GEMINI_API_KEY")
        if not raw_key or not str(raw_key).strip():
            raise ValueError("GEMINI_API_KEY environment variable is missing or empty.")
        
        self.api_key = str(raw_key).strip('"\' ')
        self.model_name = model_name
        self.client = genai.Client(api_key=self.api_key)
        logger.info(f"Initialized GeminiProvider successfully ({self.model_name}).")

    def extract(self, document_text: str) -> Dict[str, Any]:
        """Single-pass extraction (legacy). Kept for backward compatibility."""
        prompt = f"""
        You are a meticulous Project Management Assistant. 
        Extract the required tabular data to pre-fill our project tracking system from the provided document.
        Return only explicitly stated or clearly implied information. If information is missing, leave the field null.
        
        Document Text:
        {document_text}
        """

        logger.info(f"Sending document to Gemini Cloud API ({self.model_name})...")

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=genai.types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=MasterExcelTemplate,
                    temperature=0.1
                )
            )

            return json.loads(response.text)
        except Exception as e:
            logger.error(f"Failed to extract data via Gemini API ({self.model_name}): {e}")
            raise RuntimeError(f"Gemini extraction error ({self.model_name}): {str(e)}")

    def extract_batch(
        self,
        context_text: str,
        batch_schema_class: Type[BaseModel],
        batch_config: dict
    ) -> Dict[str, Any]:
        """
        RAG-based batched extraction via Gemini. Receives only relevant context chunks
        and a focused sub-schema for 2-3 sheets.
        """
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

        logger.info(f"[Gemini Batch] Extracting '{batch_name}' ({sheet_names}) via {self.model_name}...")

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=genai.types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=batch_schema_class,
                    temperature=0.1
                )
            )

            return json.loads(response.text)
        except Exception as e:
            logger.error(f"[Gemini Batch] Failed to extract '{batch_name}': {e}")
            raise RuntimeError(f"Gemini batch extraction error ({batch_name}): {str(e)}")
