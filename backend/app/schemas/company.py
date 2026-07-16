import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator

from app.core.validation import normalize_and_validate_ticker


class CompanyCreate(BaseModel):
    ticker: str
    name: str
    sector: str | None = None
    industry: str | None = None
    description: str | None = None
    market_cap: float | None = None

    @field_validator("ticker")
    @classmethod
    def _validate_ticker(cls, value: str) -> str:
        return normalize_and_validate_ticker(value)


class CompanyRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    ticker: str
    name: str
    sector: str | None = None
    industry: str | None = None
    description: str | None = None
    market_cap: float | None = None
    created_at: datetime
    updated_at: datetime | None = None
