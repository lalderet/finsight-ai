"""Embedding provider interface.

Any embedding backend (OpenAI, local model, mock, ...) implements this
interface so the rest of the app never depends on a specific provider.
"""
from abc import ABC, abstractmethod


class EmbeddingProvider(ABC):
    name: str = "base"
    dimensions: int

    @abstractmethod
    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Embed a batch of texts, returning one vector per input text."""

    def embed_text(self, text: str) -> list[float]:
        return self.embed_texts([text])[0]
