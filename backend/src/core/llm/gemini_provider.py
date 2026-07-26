# src/core/llm/gemini_provider.py
import os
import json
import logging
from typing import Dict, Any
from google import genai
from .base import BaseLLMProvider
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
from schema import MasterExcelTemplate

logger = logging.getLogger(__name__)

class GeminiProvider(BaseLLMProvider):
    def __init__(self, api_key: str = None, model_name: str = "gemini-2.5-flash"):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable is missing or empty.")
        self.model_name = model_name
        self.client = genai.Client(api_key=self.api_key)

    def extract(self, document_text: str) -> Dict[str, Any]:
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
