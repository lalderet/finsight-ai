"""Deterministic, dependency-free embedding provider for local dev/demo.

Produces stable pseudo-embeddings by hashing text into a fixed-size vector.
This lets the whole pipeline (chunking -> storage -> vector search) run and
return *consistent, semantically-blind* results without any API key. Search
quality will be poor -- it's a plumbing fallback, not a real retriever.
"""
import hashlib

from app.services.embeddings.base import EmbeddingProvider


class MockEmbeddingProvider(EmbeddingProvider):
    name = "mock"

    def __init__(self, dimensions: int = 1536):
        self.dimensions = dimensions

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        return [self._hash_embed(t) for t in texts]

    def _hash_embed(self, text: str) -> list[float]:
        vec: list[float] = []
        seed = text.encode("utf-8")
        counter = 0
        while len(vec) < self.dimensions:
            digest = hashlib.sha256(seed + counter.to_bytes(4, "big")).digest()
            for i in range(0, len(digest), 4):
                if len(vec) >= self.dimensions:
                    break
                chunk = digest[i : i + 4]
                as_int = int.from_bytes(chunk, "big")
                # Map to [-1, 1]
                vec.append((as_int / 0xFFFFFFFF) * 2 - 1)
            counter += 1
        return vec
