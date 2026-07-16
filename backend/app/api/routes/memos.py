from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_company_or_404
from app.db.session import get_db
from app.models.memo import InvestmentMemo
from app.schemas.memo import (
    InvestmentMemoRead,
    MemoGenerateRequest,
    MemoGenerateResponse,
)
from app.services.memos.generator import generate_memo

router = APIRouter(tags=["memos"])


@router.post("/api/companies/{ticker}/memos/generate", response_model=MemoGenerateResponse)
def generate(ticker: str, payload: MemoGenerateRequest, db: Session = Depends(get_db)) -> MemoGenerateResponse:
    company = get_company_or_404(ticker, db)
    memo, is_mock = generate_memo(db, company_id=company.id, top_k=payload.top_k)
    return MemoGenerateResponse(memo=InvestmentMemoRead.model_validate(memo), is_mock=is_mock)


@router.get("/api/companies/{ticker}/memos", response_model=list[InvestmentMemoRead])
def list_memos(ticker: str, db: Session = Depends(get_db)) -> list[InvestmentMemo]:
    company = get_company_or_404(ticker, db)
    return db.execute(
        select(InvestmentMemo).where(InvestmentMemo.company_id == company.id).order_by(InvestmentMemo.created_at.desc())
    ).scalars().all()
