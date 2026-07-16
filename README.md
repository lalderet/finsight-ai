# FinSight AI

An AI-powered investment research terminal: upload a company's filings and
documents, ask source-grounded research questions, generate structured risk
signals, and produce a first-draft investment memo — with every claim
traceable back to a specific chunk of a specific document.

This is a portfolio project built as the **foundation** of a real fintech AI
research platform: clean architecture and working core flows first, advanced
finance features later.

## Why it exists

Reading 10-Ks, 10-Qs, transcripts, and decks to answer a specific research
question is slow and error-prone. FinSight AI turns a company's own
documents into a queryable, cited knowledge base, and layers structured
risk and memo generation on top — the workflow a junior analyst actually
does, sped up and made auditable.

## Core features

- **Company workspaces** — per-ticker workspace for documents, chat, risks, and memos.
- **Document ingestion** — upload PDF/TXT/MD, extract → clean → chunk (with overlap) → embed → store.
- **Vector search (pgvector)** — company-scoped cosine similarity retrieval over chunks.
- **Source-grounded RAG chat** — answers cite specific chunks; says so when evidence is insufficient; never crosses company boundaries.
- **Risk signal generator** — structured JSON risks across a 9-category taxonomy (revenue, margin, debt/liquidity, competitive, customer concentration, regulatory/legal, management uncertainty, demand, cash flow), each with severity/confidence/evidence.
- **Investment memo generator** — 11-section structured memo built from retrieved chunks + existing risk signals.
- **Financial metrics** — yfinance-backed where possible, mock fallback otherwise.
- **Evaluation harness** — a starting point for measuring retrieval quality, not just vibes.
- **MCP server stub** — documents how this becomes agent-callable next, without distracting from the core app.
- **Full mock fallbacks** — the entire app runs locally with zero API keys.

## Tech stack

| Layer | Tech |
|---|---|
| Frontend | Next.js (App Router), TypeScript, Tailwind CSS |
| Backend | FastAPI, Python, SQLAlchemy, Pydantic, Uvicorn |
| Database | PostgreSQL + pgvector |
| Document processing | PyMuPDF, custom chunking |
| Embeddings | Provider abstraction — OpenAI or mock |
| LLM | Provider abstraction — OpenAI, Anthropic, or mock |
| Local dev | Docker Compose (Postgres+pgvector), separate frontend/backend dev servers |

## Project structure

```text
finsight-ai/  (this repo)
  frontend/            Next.js app (pages, components, lib/api client)
  backend/
    app/
      api/routes/      FastAPI routers (companies, documents, research, risks, memos, metrics, health)
      core/            settings/config
      db/              SQLAlchemy engine/session, declarative base, init_db()
      models/          ORM models
      schemas/         Pydantic request/response schemas
      services/
        ingestion/     extraction + chunking + pipeline orchestration
        embeddings/    provider interface + OpenAI/mock implementations + factory
        retrieval/     pgvector similarity search
        rag/           LLM provider interface + OpenAI/Anthropic/mock + RAG QA
        risks/         risk signal generator
        memos/         investment memo generator
        metrics/       yfinance + mock financial metrics
    tests/             pytest unit/smoke tests
  mcp-server/          future-ready MCP stub (tools/resources/prompts documented, not wired up)
  evals/               retrieval evaluation script + sample questions
  docs/                PRD, architecture, demo script
  docker-compose.yml   Postgres + pgvector
  .env.example
```

## How to run locally

### 1. Start the database

```bash
docker compose up -d db
```

### 2. Backend

```bash
cd backend
cp ../.env.example ../.env   # if you haven't already, from the repo root
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The backend creates the `vector` extension and all tables automatically on
startup (`init_db()` in `app/db/base.py`). API docs at
`http://localhost:8000/docs`.

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

### 4. (Optional) MCP server stub

```bash
cd mcp-server
npm install
npm run dev   # prints the planned tool/resource/prompt catalog
```

### 5. (Optional) Run backend tests

```bash
cd backend
pytest
```

`test_chunking.py` needs no external services. `test_health.py` needs the
Postgres container running (it calls `init_db()` on app startup).

### 6. (Optional) Run the retrieval eval

```bash
python evals/retrieval_eval.py
```

Requires the backend running and at least one processed document for the
tickers in `evals/test_questions.json`.

## Environment variables

See `.env.example` for the full list with defaults. Highlights:

| Variable | Purpose | Local default |
|---|---|---|
| `DATABASE_URL` | Postgres connection string | points at the docker-compose `db` service |
| `EMBEDDING_PROVIDER` | `mock` \| `openai` | `mock` |
| `LLM_PROVIDER` | `mock` \| `openai` \| `anthropic` | `mock` |
| `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` | required only if not using `mock` | empty |
| `UPLOAD_DIR` | where uploaded files are saved | `./backend/uploads` |
| `NEXT_PUBLIC_API_BASE_URL` | frontend → backend URL | `http://localhost:8000` |

With no API keys set, embeddings use a deterministic hash-based mock vector
and the LLM returns a clearly-labeled mock response that still echoes the
retrieved context, so the full pipeline is demonstrable without any
external service.

## API overview

| Group | Endpoints |
|---|---|
| Health | `GET /api/health` |
| Companies | `POST /api/companies`, `GET /api/companies/{ticker}` |
| Documents | `POST /api/companies/{ticker}/documents/upload`, `GET /api/companies/{ticker}/documents`, `POST /api/documents/{document_id}/process` |
| Research | `POST /api/companies/{ticker}/research/retrieve`, `POST /api/companies/{ticker}/research/ask` |
| Risks | `POST /api/companies/{ticker}/risks/generate`, `GET /api/companies/{ticker}/risks` |
| Memos | `POST /api/companies/{ticker}/memos/generate`, `GET /api/companies/{ticker}/memos` |
| Metrics | `GET /api/companies/{ticker}/metrics` |

Full interactive docs (request/response schemas) at `/docs` once the
backend is running.

## Current limitations

- No auth — anyone with network access to the backend can read/write any
  company's data. Fine for local/portfolio use, not for multi-tenant
  deployment.
- Mock embeddings are semantically blind (hash-based) — real retrieval
  quality requires a real embedding provider.
- Risk/memo generation trusts LLM JSON output with best-effort parsing;
  malformed output falls back to mock content rather than retrying.
- No Alembic migrations — schema changes require a fresh database in this
  MVP (`Base.metadata.create_all` only adds new tables, it doesn't alter
  existing ones).
- `yfinance` can be rate-limited or return incomplete data for some
  tickers; the mock fallback then kicks in silently (labeled `is_mock` in
  the API response).
- No background job queue — document processing happens synchronously in
  the request/response cycle, so large PDFs will block that request.

## Future roadmap

Roughly in priority order:

1. Alembic migrations instead of `create_all`.
2. Background processing (e.g. a task queue) for document ingestion instead
   of synchronous blocking.
3. Real MCP server implementation (wire up `mcp-server/` to the SDK's
   `Server` class and the FastAPI backend).
4. SEC EDGAR ingestion (auto-fetch 10-K/10-Q filings by ticker).
5. Authentication + per-user workspaces.
6. Better chunking (structure-aware: section/table detection in filings).
7. A real evaluation suite: faithfulness scoring, retrieval precision/recall
   against a labeled set, regression tracking over time via `EvaluationRun`.
8. Peer comparison / multi-company analysis (`compare_companies`).
9. Streaming responses in the research chat.
10. Valuation modules (comps, simple DCF) as a separate, clearly-labeled
    "model output, not advice" feature.
11. Production deployment hardening (secrets management, rate limiting,
    observability).

## Disclaimer

FinSight AI is a research/portfolio project. Nothing it produces is
investment advice.
