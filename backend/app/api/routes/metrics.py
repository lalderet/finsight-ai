from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_company_or_404
from app.db.session import get_db
from app.schemas.metrics import CompanyMetrics
from app.services.metrics.provider import get_company_metrics

router = APIRouter(tags=["metrics"])


@router.get("/api/companies/{ticker}/metrics", response_model=CompanyMetrics)
def metrics(ticker: str, db: Session = Depends(get_db)) -> CompanyMetrics:
    company = get_company_or_404(ticker, db)
    return get_company_metrics(company.ticker)
