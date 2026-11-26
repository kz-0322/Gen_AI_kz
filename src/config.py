"""Application configuration using Pydantic Settings."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Global configuration settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Runtime
    APP_ENV: str = "development"
    DEBUG: bool = True
    PORT: int = 8000
    DEMO_MODE: bool = True

    # Database & Cache
    DATABASE_URL: str = "sqlite:///./data/assistant.db"
    REDIS_URL: str = "redis://localhost:6379/0"

    # Vector Database (Qdrant)
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333
    QDRANT_COLLECTION: str = "agri_knowledge"
    QDRANT_EMBEDDING_VERSION: str = "v1"

    # Security
    SECRET_KEY: str = "demo-secret-key-change-in-production-sagveek-2026"
    ADMIN_API_KEY: str = "admin-secret-key-2026"
    WHATSAPP_VERIFY_TOKEN: str = "agri_assistant_verify_token_secure"
    WHATSAPP_API_TOKEN: str = "mock_whatsapp_token"
    WHATSAPP_PHONE_NUMBER_ID: str = "mock_phone_number_id"
    WHATSAPP_APP_SECRET: str = "mock_app_secret"

    # Providers
    ASR_PROVIDER: str = "mock"  # mock | faster-whisper | bhashini | ai4bharat
    WHISPER_MODEL_SIZE: str = "base"
    TRANSLATION_PROVIDER: str = "mock"  # mock | nllb | indictrans2
    EMBEDDING_PROVIDER: str = "mock"  # mock | bge-m3 | multilingual-e5
    RERANKER_PROVIDER: str = "mock"  # mock | cross-encoder
    LLM_PROVIDER: str = "mock"  # mock | openai | ollama | qwen
    LLM_MODEL: str = "qwen2.5-1.5b-instruct"
    OPENAI_API_BASE: str = "http://localhost:11434/v1"
    OPENAI_API_KEY: str = "mock-key"
    TTS_PROVIDER: str = "mock"  # mock | bhashini | indic-tts | mms | gtts
    MANDI_TOOL_MODE: str = "mock"  # mock | agmarknet
    WEATHER_TOOL_MODE: str = "mock"  # mock | imd | open-meteo

    # Confidence & Safety
    CONFIDENCE_THRESHOLD_ANSWER: float = 0.70
    CONFIDENCE_THRESHOLD_REPEAT: float = 0.50
    EVIDENCE_COVERAGE_THRESHOLD: float = 0.65
    STRICT_PESTICIDE_CHECK: bool = True
    KISAN_CALL_CENTRE_NUMBER: str = "1800-180-1551"

    # Privacy & Compliance
    DATA_RETENTION_DAYS: int = 90
    ENABLE_PII_MASKING: bool = True


@lru_cache()
def get_settings() -> Settings:
    """Retrieve cached application settings."""
    return Settings()
