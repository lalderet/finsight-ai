from pydantic import BaseModel


class CompanyMetrics(BaseModel):
    ticker: str
    stock_price: float | None = None
    market_cap: float | None = None
    revenue: float | None = None
    revenue_growth: float | None = None
    gross_margin: float | None = None
    operating_margin: float | None = None
    net_income: float | None = None
    cash: float | None = None
    debt: float | None = None
    free_cash_flow: float | None = None
    is_mock: bool = False
    source: str = "mock"
