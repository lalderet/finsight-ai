from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_company_or_404
from app.db.session import get_db
from app.models.risk import RiskSignal
from app.schemas.risk import RiskGenerateRequest, RiskGenerateResponse, RiskSignalRead
from app.services.risks.generator import generate_risks

router = APIRouter(tags=["risks"])


@router.post("/api/companies/{ticker}/risks/generate", response_model=RiskGenerateResponse)
def generate(ticker: str, payload: RiskGenerateRequest, db: Session = Depends(get_db)) -> RiskGenerateResponse:
    company = get_company_or_404(ticker, db)
    signals, is_mock = generate_risks(db, company_id=company.id, top_k=payload.top_k)
    return RiskGenerateResponse(
        company_id=company.id,
        risks=[RiskSignalRead.model_validate(s) for s in signals],
        is_mock=is_mock,
    )


@router.get("/api/companies/{ticker}/risks", response_model=list[RiskSignalRead])
def list_risks(ticker: str, db: Session = Depends(get_db)) -> list[RiskSignal]:
    company = get_company_or_404(ticker, db)
    return db.execute(
        select(RiskSignal).where(RiskSignal.company_id == company.id).order_by(RiskSignal.created_at.desc())
    ).scalars().all()
