import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MemoGenerateRequest(BaseModel):
    top_k: int | None = None


class InvestmentMemoRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    company_id: uuid.UUID
    memo_title: str
    memo_text: str
    cited_chunk_ids: list[uuid.UUID] | None = None
    created_at: datetime
    updated_at: datetime | None = None


class MemoGenerateResponse(BaseModel):
    memo: InvestmentMemoRead
    is_mock: bool = False
