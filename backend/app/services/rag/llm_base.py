"""LLM provider interface.

Every provider (OpenAI, Anthropic, mock) implements `complete`, taking a
system prompt and user prompt and returning plain text. Callers that need
structured JSON (risk generator, memo generator) parse the text themselves
and are resilient to minor formatting issues.
"""
from abc import ABC, abstractmethod


class LLMProvider(ABC):
    name: str = "base"

    @abstractmethod
    def complete(self, system_prompt: str, user_prompt: str, max_tokens: int = 1500) -> str:
        """Return a text completion for the given prompts."""
