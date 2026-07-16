"""Selects an LLM provider based on settings, with safe mock fallback."""
from functools import lru_cache

from app.core.config import get_settings
from app.services.rag.llm_base import LLMProvider
from app.services.rag.mock_llm import MockLLMProvider


@lru_cache
def get_llm_provider() -> LLMProvider:
    settings = get_settings()

    if settings.llm_provider == "openai" and settings.openai_api_key:
        try:
            from app.services.rag.openai_llm import OpenAILLMProvider

            return OpenAILLMProvider(
                api_key=settings.openai_api_key, model=settings.openai_llm_model
            )
        except Exception:
            pass

    if settings.llm_provider == "anthropic" and settings.anthropic_api_key:
        try:
            from app.services.rag.anthropic_llm import AnthropicLLMProvider

            return AnthropicLLMProvider(
                api_key=settings.anthropic_api_key, model=settings.anthropic_llm_model
            )
        except Exception:
            pass

    return MockLLMProvider()
