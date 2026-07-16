"""FinSight AI backend entrypoint."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import companies, documents, health, memos, metrics, research, risks
from app.core.config import get_settings
from app.db.base import init_db

settings = get_settings()

app = FastAPI(
    title="FinSight AI API",
    description="AI-powered investment research terminal: document ingestion, RAG, risk signals, and memo generation.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_db()


app.include_router(health.router)
app.include_router(companies.router)
app.include_router(documents.router)
app.include_router(research.router)
app.include_router(risks.router)
app.include_router(memos.router)
app.include_router(metrics.router)
