"""Selects an embedding provider based on settings, with safe mock fallback."""
from functools import lru_cache

from app.core.config import get_settings
from app.services.embeddings.base import EmbeddingProvider
from app.services.embeddings.mock_provider import MockEmbeddingProvider


@lru_cache
def get_embedding_provider() -> EmbeddingProvider:
    settings = get_settings()

    if settings.embedding_provider == "openai" and settings.openai_api_key:
        try:
            from app.services.embeddings.openai_provider import OpenAIEmbeddingProvider

            return OpenAIEmbeddingProvider(
                api_key=settings.openai_api_key,
                model=settings.openai_embedding_model,
                dimensions=settings.embedding_dim,
            )
        except Exception:
            # Fall through to mock if the SDK/key is misconfigured.
            pass

    return MockEmbeddingProvider(dimensions=settings.embedding_dim)
