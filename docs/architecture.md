# FinSight AI — Architecture

## High-level overview

```
┌─────────────┐      HTTP/JSON       ┌──────────────────┐
│  Next.js    │ ───────────────────▶ │   FastAPI backend │
│  frontend   │ ◀─────────────────── │   (app/)          │
└─────────────┘                      └─────────┬────────┘
                                                │
                          ┌─────────────────────┼─────────────────────┐
                          ▼                     ▼                     ▼
                 ┌────────────────┐   ┌──────────────────┐  ┌──────────────────┐
                 │ PostgreSQL     │   │ Embedding provider│  │ LLM provider      │
                 │ + pgvector     │   │ (OpenAI | mock)    │  │ (OpenAI/Anthropic │
                 │ (companies,    │   └──────────────────┘  │  | mock)          │
                 │  documents,    │                          └──────────────────┘
                 │  chunks, risks,│
                 │  memos, ...)   │
                 └────────────────┘

┌────────────────┐
│  mcp-server/    │  (stub — not yet wired to the backend; see mcp-server/README.md)
└────────────────┘
```

## Backend module layout

```
backend/app/
  core/        # settings (env vars), cross-cutting config
  db/          # SQLAlchemy engine/session, declarative base, init_db()
  models/      # ORM models (one file per entity)
  schemas/     # Pydantic request/response models
  api/routes/  # FastAPI routers, one per resource group
  services/
    ingestion/   # extract.py (PDF/TXT/MD), chunking.py, pipeline.py (orchestration)
    embeddings/  # base.py (interface), openai_provider.py, mock_provider.py, factory.py
    rag/         # llm_base.py (interface), openai/anthropic/mock providers, llm_factory.py, qa.py
    retrieval/   # vector_search.py (pgvector cosine similarity, company-scoped)
    risks/       # generator.py (structured risk signal generation)
    memos/       # generator.py (structured memo generation)
    metrics/     # provider.py (yfinance + mock fallback)
```

Each `services/*` package is independently testable and has no dependency on
FastAPI — routes are thin wrappers that call into services.

## Data flow: document ingestion

1. `POST /api/companies/{ticker}/documents/upload` saves the raw file to
   `UPLOAD_DIR/{company_id}/{document_id}.{ext}` and creates a `Document`
   row with `status=pending`.
2. `POST /api/documents/{document_id}/process` runs
   `services/ingestion/pipeline.py::process_document`:
   - `extract.py` pulls per-page text (PyMuPDF for PDFs, plain read for
     TXT/MD) and cleans whitespace.
   - `chunking.py` splits the concatenated text into ~800–1200 token
     windows (proxied as ~4 chars/token) with ~150 token overlap, preferring
     paragraph/sentence boundaries, and tracks which page each chunk starts
     on.
   - `embeddings/factory.py` picks a provider (mock by default) and embeds
     all chunks in one batch call.
   - Chunks + embeddings + metadata are written to `document_chunks`
     (pgvector `vector` column), and `document.status` becomes `processed`
     (or `failed` on error).

## Data flow: RAG question answering

1. `POST /api/companies/{ticker}/research/ask` calls
   `services/rag/qa.py::answer_question`.
2. `retrieval/vector_search.py` embeds the question and runs a pgvector
   cosine-distance `ORDER BY ... LIMIT k` query filtered to
   `company_id = ...` — this is the retrieval boundary that keeps companies'
   evidence separate.
3. Retrieved chunks are formatted into a numbered context block and passed,
   with a strict grounding system prompt, to `llm_factory.py`'s selected
   provider.
4. The `ResearchQuestion` and `GeneratedAnswer` rows are persisted (with
   `cited_chunk_ids` and a naive average-similarity `confidence_score`), and
   the API returns the answer plus source snippets.
5. If no LLM key is configured, `MockLLMProvider` returns the retrieved
   context verbatim (clearly labeled), so the retrieval half of the pipeline
   is still demonstrable end-to-end.

## Data flow: risk signals & memos

Both follow the same shape: retrieve a broad set of company chunks →
prompt an LLM for structured output → parse/validate → persist → return.
- `risks/generator.py` asks for a JSON array matching the 9-category
  taxonomy and parses it defensively (falls back to mock risks if the LLM
  output isn't valid JSON).
- `memos/generator.py` asks for the 11 required sections in a fixed prompt
  and additionally passes in the company's most recent `RiskSignal` rows so
  the "Risk Signals" section of the memo is consistent with the risk panel.

## Database schema

See `backend/app/models/*.py` for the authoritative definitions; matches the
entities in `docs/PRD.md`. `document_chunks.embedding` is a pgvector
`Vector(embedding_dim)` column (`embedding_dim` defaults to 1536 to match
`text-embedding-3-small`; the mock provider also emits 1536-dim vectors so
schema doesn't need to change when switching providers).

Migrations: this MVP uses `Base.metadata.create_all()` at FastAPI startup
rather than Alembic, to minimize setup friction. Swap to Alembic once the
schema needs versioned migrations (see README "Future Roadmap").

## Frontend

Next.js App Router, two routes:
- `/` — ticker entry.
- `/company/[ticker]` — workspace. Fetches (or creates) the company, then
  loads metrics/documents/risks/memos in parallel client-side via
  `lib/api.ts`, a small typed fetch wrapper around the FastAPI backend.

No server-side rendering of backend data is used in v0.1 (everything is
client-fetched) to keep the data flow simple and avoid duplicating
API-base-URL handling between server and client contexts.

## MCP server

`mcp-server/` is a stub only — see `mcp-server/README.md`. It documents the
intended tools/resources/prompts as plain TypeScript data (no MCP SDK wiring
yet) so the eventual implementation has a clear, reviewed spec to build
against.
