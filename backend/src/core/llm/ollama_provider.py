# src/core/llm/ollama_provider.py
import json
import logging
from typing import Dict, Any, List, Type
import ollama
from pydantic import BaseModel
from .base import BaseLLMProvider
import sys
import os

# Ensure src path is importable
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
from schema import MasterExcelTemplate

logger = logging.getLogger(__name__)


class OllamaProvider(BaseLLMProvider):
    def __init__(self, model_name: str = "llama3.1:8b"):
        self.model_name = model_name

    def extract(self, document_text: str) -> Dict[str, Any]:
        """Single-pass extraction (legacy). Kept for backward compatibility."""
        prompt = f"""
        You are a meticulous Project Management Assistant. 
        Extract the required tabular data to pre-fill our project tracking system from the provided document.
        Return only explicitly stated or clearly implied information. If information is missing, leave the field null.
        
        Document Text:
        {document_text}
        """

        logger.info(f"Sending document to local Ollama model ({self.model_name})...")

        try:
            response = ollama.chat(
                model=self.model_name,
                messages=[
                    {'role': 'system', 'content': 'You are a precise data extraction AI. Output strictly valid JSON matching the requested schema.'},
                    {'role': 'user', 'content': prompt}
                ],
                format=MasterExcelTemplate.model_json_schema(),
                options={
                    'temperature': 0.0,
                    'num_ctx': 8192
                }
            )

            extracted_text = response['message']['content']
            return json.loads(extracted_text)

        except Exception as e:
            logger.error(f"Failed to extract data via Ollama ({self.model_name}): {e}")
            raise RuntimeError(f"Ollama extraction error ({self.model_name}): {str(e)}")

    def extract_batch(
        self,
        context_text: str,
        batch_schema_class: Type[BaseModel],
        batch_config: dict
    ) -> Dict[str, Any]:
        """
        RAG-based batched extraction. Receives only relevant context chunks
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

        logger.info(f"[Ollama Batch] Extracting '{batch_name}' ({sheet_names}) via {self.model_name}...")

        try:
            response = ollama.chat(
                model=self.model_name,
                messages=[
                    {
                        'role': 'system',
                        'content': (
                            'You are a precise data extraction AI. '
                            'Output strictly valid JSON matching the requested schema. '
                            'Only extract information that is explicitly present in the provided context. '
                            'Set missing fields to null.'
                        )
                    },
                    {'role': 'user', 'content': prompt}
                ],
                format=batch_schema_class.model_json_schema(),
                options={
                    'temperature': 0.0,
                    'num_ctx': 8192
                }
            )

            extracted_text = response['message']['content']
            return json.loads(extracted_text)

        except Exception as e:
            logger.error(f"[Ollama Batch] Failed to extract '{batch_name}': {e}")
            raise RuntimeError(f"Ollama batch extraction error ({batch_name}): {str(e)}")

    @staticmethod
    def list_models() -> List[Dict[str, Any]]:
        """
        Queries installed local Ollama models and attaches performance/compute cost hints.
        """
        try:
            installed = ollama.list()
            models_info = []
            models_list = installed.get('models', []) if isinstance(installed, dict) else getattr(installed, 'models', [])

            for m in models_list:
                name = m.get('name') if isinstance(m, dict) else getattr(m, 'model', getattr(m, 'name', str(m)))
                size = m.get('size') if isinstance(m, dict) else getattr(m, 'size', 0)

                size_gb = round(size / (1024 ** 3), 2) if size else 0

                # Estimate speed & latency based on parameter size / file size
                if "70b" in name.lower() or size_gb > 16:
                    speed = "Heavy / Slow"
                    est_time = "~1-3 minutes"
                    badge_color = "red"
                elif "13b" in name.lower() or "14b" in name.lower() or (8 < size_gb <= 16):
                    speed = "Moderate"
                    est_time = "~20-60 seconds"
                    badge_color = "yellow"
                else:
                    speed = "Fast"
                    est_time = "~5-20 seconds"
                    badge_color = "green"

                models_info.append({
                    "id": name,
                    "name": name,
                    "size_gb": size_gb,
                    "speed": speed,
                    "est_time": est_time,
                    "badge_color": badge_color
                })

            if not models_info:
                models_info.append({
                    "id": "llama3.1:8b",
                    "name": "llama3.1:8b (Default)",
                    "size_gb": 4.7,
                    "speed": "Fast",
                    "est_time": "~10-30 seconds",
                    "badge_color": "green"
                })

            return models_info
        except Exception as e:
            logger.warning(f"Could not fetch Ollama models list: {e}")
            return [{
                "id": "llama3.1:8b",
                "name": "llama3.1:8b (Default)",
                "size_gb": 4.7,
                "speed": "Fast",
                "est_time": "~10-30 seconds",
                "badge_color": "green"
            }]
