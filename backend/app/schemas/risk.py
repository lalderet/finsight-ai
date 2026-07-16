import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class RiskGenerateRequest(BaseModel):
    top_k: int | None = None


class RiskSignalRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    company_id: uuid.UUID
    risk_name: str
    category: str
    severity: str
    confidence_score: float | None = None
    explanation: str
    evidence_chunk_ids: list[uuid.UUID] | None = None
    created_at: datetime


class RiskGenerateResponse(BaseModel):
    company_id: uuid.UUID
    risks: list[RiskSignalRead]
    is_mock: bool = False
