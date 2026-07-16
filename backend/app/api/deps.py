"""Shared FastAPI dependencies."""
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.validation import normalize_and_validate_ticker
from app.models.company import Company


def get_company_or_404(ticker: str, db: Session) -> Company:
    try:
        normalized = normalize_and_validate_ticker(ticker)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    company = db.execute(
        select(Company).where(Company.ticker == normalized)
    ).scalar_one_or_none()
    if company is None:
        raise HTTPException(status_code=404, detail=f"Company '{normalized}' not found")
    return company
