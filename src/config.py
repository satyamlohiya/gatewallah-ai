from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # LLM Configuration
    llm_provider: Literal["openai", "gemini", "ollama"] = "openai"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    # Embeddings
    embedding_provider: Literal["openai", "sentence_transformers"] = "openai"
    embedding_model: str = "text-embedding-3-small"

    # Vector Store
    chroma_persist_dir: str = "./storage/chromadb"
    chroma_collection_name: str = "documents"

    # Redis (Celery)
    redis_url: str = "redis://localhost:6379/0"

    # MongoDB
    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_db: str = "gatewallah_ai"

    # Storage
    upload_dir: str = "./storage/uploads"
    processed_dir: str = "./storage/processed"
    max_file_size_mb: int = 50

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    debug: bool = False

    @property
    def max_file_size_bytes(self) -> int:
        return self.max_file_size_mb * 1024 * 1024

    @property
    def upload_path(self) -> Path:
        path = Path(self.upload_dir)
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def processed_path(self) -> Path:
        path = Path(self.processed_dir)
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def chroma_path(self) -> Path:
        path = Path(self.chroma_persist_dir)
        path.mkdir(parents=True, exist_ok=True)
        return path


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
