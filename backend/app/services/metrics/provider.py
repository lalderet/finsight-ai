"""Financial metrics: tries yfinance, falls back to clearly-labeled mock data.

This is a placeholder foundation -- see docs/architecture.md for how this
should evolve (e.g. into a proper market-data provider abstraction, similar
to the embeddings/LLM factories).
"""
import random

from app.schemas.metrics import CompanyMetrics


def get_company_metrics(ticker: str) -> CompanyMetrics:
    try:
        return _yfinance_metrics(ticker)
    except Exception:
        return _mock_metrics(ticker)


def _yfinance_metrics(ticker: str) -> CompanyMetrics:
    import yfinance as yf  # optional dependency

    t = yf.Ticker(ticker)
    info = t.info or {}
    if not info or info.get("regularMarketPrice") is None and info.get("currentPrice") is None:
        raise ValueError("yfinance returned no usable data")

    price = info.get("currentPrice") or info.get("regularMarketPrice")
    revenue = info.get("totalRevenue")
    gross_margin = info.get("grossMargins")
    operating_margin = info.get("operatingMargins")

    return CompanyMetrics(
        ticker=ticker.upper(),
        stock_price=price,
        market_cap=info.get("marketCap"),
        revenue=revenue,
        revenue_growth=info.get("revenueGrowth"),
        gross_margin=gross_margin,
        operating_margin=operating_margin,
        net_income=info.get("netIncomeToCommon"),
        cash=info.get("totalCash"),
        debt=info.get("totalDebt"),
        free_cash_flow=info.get("freeCashflow"),
        is_mock=False,
        source="yfinance",
    )


def _mock_metrics(ticker: str) -> CompanyMetrics:
    # Deterministic-ish pseudo data seeded by ticker so repeated calls are stable.
    rng = random.Random(ticker.upper())
    revenue = round(rng.uniform(1e9, 5e10), 2)
    return CompanyMetrics(
        ticker=ticker.upper(),
        stock_price=round(rng.uniform(10, 500), 2),
        market_cap=round(revenue * rng.uniform(2, 8), 2),
        revenue=revenue,
        revenue_growth=round(rng.uniform(-0.05, 0.35), 3),
        gross_margin=round(rng.uniform(0.3, 0.75), 3),
        operating_margin=round(rng.uniform(0.05, 0.35), 3),
        net_income=round(revenue * rng.uniform(0.02, 0.2), 2),
        cash=round(rng.uniform(1e8, 2e10), 2),
        debt=round(rng.uniform(1e8, 2e10), 2),
        free_cash_flow=round(revenue * rng.uniform(0.02, 0.15), 2),
        is_mock=True,
        source="mock",
    )
