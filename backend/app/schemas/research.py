import uuid
from datetime import datetime

from pydantic import BaseModel


class RetrieveRequest(BaseModel):
    query: str
    top_k: int | None = None


class SourceSnippet(BaseModel):
    chunk_id: uuid.UUID
    document_id: uuid.UUID
    document_title: str
    chunk_index: int
    section_title: str | None = None
    page_number: int | None = None
    snippet: str
    similarity: float


class RetrieveResponse(BaseModel):
    query: str
    results: list[SourceSnippet]


class AskRequest(BaseModel):
    question: str
    top_k: int | None = None


class AskResponse(BaseModel):
    question_id: uuid.UUID
    answer_id: uuid.UUID
    question: str
    answer: str
    citations: list[SourceSnippet]
    confidence_score: float | None = None
    is_mock: bool = False
    created_at: datetime
