from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    APP_NAME: str = "EnterpriseIQ"
    APP_ENV: str = "development"
    DEBUG: bool = True

    AI_PROVIDER: str = "ollama"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2:3b"

    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"

    EMBEDDING_MODEL: str = "nomic-embed-text"
    CHROMA_PERSIST_DIRECTORY: str = str(
        PROJECT_ROOT / "data" / "chroma_db"
    )
    COLLECTION_NAME: str = "enterprise_documents"

    DOCUMENTS_DIRECTORY: str = str(
        PROJECT_ROOT / "data" / "documents"
    )
    PROCESSED_DIRECTORY: str = str(
        PROJECT_ROOT / "data" / "processed"
    )

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


settings = Settings()