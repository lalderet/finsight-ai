from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_company_or_404
from app.db.session import get_db
from app.models.company import Company
from app.schemas.company import CompanyCreate, CompanyRead

router = APIRouter(prefix="/api/companies", tags=["companies"])


@router.post("", response_model=CompanyRead, status_code=201)
def create_company(payload: CompanyCreate, db: Session = Depends(get_db)) -> Company:
    ticker = payload.ticker.upper()
    existing = db.execute(select(Company).where(Company.ticker == ticker)).scalar_one_or_none()
    if existing:
        return existing

    company = Company(
        ticker=ticker,
        name=payload.name,
        sector=payload.sector,
        industry=payload.industry,
        description=payload.description,
        market_cap=payload.market_cap,
    )
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


@router.get("/{ticker}", response_model=CompanyRead)
def get_company(ticker: str, db: Session = Depends(get_db)) -> Company:
    return get_company_or_404(ticker, db)
