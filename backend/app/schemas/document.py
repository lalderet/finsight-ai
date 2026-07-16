import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    company_id: uuid.UUID
    title: str
    document_type: str
    source_url: str | None = None
    file_path: str | None = None
    filing_date: date | None = None
    fiscal_period: str | None = None
    status: str
    created_at: datetime


class DocumentUploadResponse(BaseModel):
    document: DocumentRead
    message: str


class DocumentProcessResponse(BaseModel):
    document_id: uuid.UUID
    status: str
    chunk_count: int
    message: str


class ChunkRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    document_id: uuid.UUID
    chunk_text: str
    chunk_index: int
    section_title: str | None = None
    page_number: int | None = None
    token_count: int | None = None
