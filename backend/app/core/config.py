"""Central application settings, loaded from environment variables / .env."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(REPO_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Database
    database_url: str = "postgresql+psycopg://finsight:finsight@localhost:5432/finsight"

    # Provider selection ("mock" needs no API key)
    embedding_provider: str = "mock"
    llm_provider: str = "mock"

    # API keys
    openai_api_key: str = ""
    anthropic_api_key: str = ""

    # Model overrides
    openai_embedding_model: str = "text-embedding-3-small"
    openai_llm_model: str = "gpt-4o-mini"
    anthropic_llm_model: str = "claude-sonnet-5"

    # Embedding dimensionality. Must match the pgvector column definition.
    # text-embedding-3-small = 1536 dims; the mock provider also emits 1536.
    embedding_dim: int = 1536

    # Storage
    upload_dir: str = str(REPO_ROOT / "backend" / "uploads")

    # Chunking
    chunk_target_tokens: int = 1000
    chunk_overlap_tokens: int = 150

    # Retrieval
    retrieval_top_k: int = 8

    # CORS
    cors_allow_origins: list[str] = ["http://localhost:3000"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
