# src/config.py
import os
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ENV_FILE_PATH = os.path.join(BASE_DIR, ".env")


class Settings(BaseSettings):
    """
    Centralized configuration management with validation and environment loading.
    """
    # System & App
    APP_NAME: str = "PM Onboarding Automated Pipeline API"
    ENV: str = "development"
    DEBUG: bool = True

    # Security & Soft Auth
    API_SECRET_KEY: Optional[str] = None

    # CORS & Network Security
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000"
    ]

    # File Upload Guardrails
    MAX_UPLOAD_SIZE_MB: int = 25
    ALLOWED_EXTENSIONS: List[str] = [".pdf", ".docx", ".doc"]
    ALLOWED_MIME_TYPES: List[str] = [
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/msword"
    ]

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 10

    # Cloud AI - Google Gemini
    GEMINI_API_KEY: Optional[str] = None

    # Cloud AI - Azure OpenAI (Microsoft Solution)
    AZURE_OPENAI_API_KEY: Optional[str] = None
    AZURE_OPENAI_ENDPOINT: Optional[str] = None
    AZURE_OPENAI_API_VERSION: str = "2024-08-01-preview"
    AZURE_OPENAI_DEPLOYMENT_NAME: str = "gpt-4o"

    model_config = SettingsConfigDict(
        env_file=ENV_FILE_PATH,
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def max_upload_size_bytes(self) -> int:
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    @property
    def is_auth_enabled(self) -> bool:
        """
        Soft Auth Mode check: Auth is enabled only if API_SECRET_KEY is defined and non-empty in .env.
        If omitted or empty, auth is bypassed (ideal for local dev).
        """
        return bool(self.API_SECRET_KEY and self.API_SECRET_KEY.strip())

    @property
    def is_azure_configured(self) -> bool:
        """
        Plug-and-Play check: Returns True if Azure OpenAI API key and Endpoint are set.
        """
        return bool(
            self.AZURE_OPENAI_API_KEY and self.AZURE_OPENAI_API_KEY.strip() and
            self.AZURE_OPENAI_ENDPOINT and self.AZURE_OPENAI_ENDPOINT.strip()
        )


settings = Settings()
