"""Declarative base + database bootstrap (pgvector extension, table creation).

This project uses SQLAlchemy's `Base.metadata.create_all` at startup rather
than Alembic migrations, to keep the MVP simple to run. Swap in Alembic once
the schema stabilizes -- see docs/architecture.md.
"""
from sqlalchemy import text
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


def init_db() -> None:
    """Create the pgvector extension (if missing) and all ORM tables."""
    from app.db.session import engine

    # Import models so they are registered on Base.metadata before create_all.
    from app.models import (  # noqa: F401
        chunk,
        company,
        document,
        evaluation,
        memo,
        research,
        risk,
    )

    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))

    Base.metadata.create_all(bind=engine)
