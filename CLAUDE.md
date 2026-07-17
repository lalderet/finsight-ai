# FinSight AI

AI-powered investment research terminal: company workspaces, document ingestion
(PDF/TXT/MD → chunk → embed → pgvector), company-scoped RAG chat with citations,
structured risk signal generation, and investment memo generation. Portfolio
project — foundation-first, not production-hardened. See `docs/PRD.md` for the
condensed product spec and `docs/architecture.md` for data flow.

Repo: https://github.com/lalderet/finsight-ai (public)

## Stack

- Frontend: Next.js 14 (App Router) / TypeScript / Tailwind, client-fetched (no SSR data)
- Backend: FastAPI / SQLAlchemy / Pydantic v2, `Base.metadata.create_all()` at
  startup instead of Alembic (see `app/db/base.py::init_db`)
- DB: PostgreSQL + pgvector (`document_chunks.embedding` is `Vector(1536)`)
- Embeddings & LLM: both behind provider interfaces (`app/services/embeddings/`,
  `app/services/rag/`) with OpenAI/Anthropic implementations plus a **mock
  fallback that's the default** — the whole app runs with zero API keys.
  `EMBEDDING_PROVIDER`/`LLM_PROVIDER` env vars pick the provider.
- `mcp-server/` is a **documented stub only** — tools/resources/prompts are
  typed data describing the intended surface, not wired to the MCP SDK yet.

## Local dev environment (this machine's specifics)

The sandbox this was originally built in had no Docker/Node/Postgres
preinstalled. What's actually running locally:

- **Postgres 18** (not 16) via Homebrew, with pgvector manually linked in
  (`brew install pgvector` bottles for @17/@18, not @16 — files were copied
  into `postgresql@18`'s lib/share dirs by hand). `docker-compose.yml` itself
  (the `pgvector/pgvector:pg16` image) **was separately verified to work**
  via a colima+docker CLI install — see conversation history if this needs
  re-verifying. Either path is fine; native Postgres is what's actually
  running day-to-day.
- **Node** was hand-downloaded from nodejs.org into `.local-tools/` (gitignored)
  because `brew install node` tried to compile LLVM from source and failed.
  If Node isn't on `PATH` in a new terminal, either `brew install node`
  properly or re-download to `.local-tools/`.
- Live dev servers (when running) are typically backend on `:8000`, frontend
  on `:3000`, native Postgres on `:5432`, db name `finsight`.

## Key decisions / gotchas from the build (read before "fixing" these again)

- **`UPLOAD_DIR`**: must be either unset (uses the robust absolute default in
  `app/core/config.py`) or an absolute path. A relative path resolves against
  wherever `uvicorn` was launched from — this caused a real
  `backend/backend/uploads/` nesting bug once. Fixed by leaving it commented
  out in `.env.example`.
- **Ticker validation**: tickers are validated both server-side
  (`app/core/validation.py`, enforced in `CompanyCreate` schema and
  `get_company_or_404`) and client-side (`frontend/lib/utils.ts`
  `isValidTicker`/`normalizeTicker`, enforced on the home page before
  navigating *and* on the workspace page, which must `decodeURIComponent`
  the route param before validating — the dynamic segment can arrive still
  percent-encoded). This was a real bug: typing a company name with a space
  into the ticker field silently created a workspace with a literal
  `%20`-encoded ticker.
- **`EvaluationRun`**: `evals/retrieval_eval.py` persists rows via a direct
  `psycopg` connection (not through the backend package) so the eval script
  stays runnable standalone. Don't assume this table is unused — it's
  populated on every eval run unless `--no-db` is passed.
- **Recharts**: actually used now, in `frontend/components/MetricsChart.tsx`
  (revenue growth / gross margin / operating margin bar comparison). It's a
  single-snapshot bar chart, not a trend line — there's no historical metrics
  data model yet.
- **Market Snapshot vs Financial Metrics**: intentionally two separate
  components/panels (`MarketSnapshotCards.tsx`, `MetricsCards.tsx`), not one.
- Git commit identity for this repo is set **locally** (`git config --local`),
  not globally: `Levi Alderete <216613779+lalderet@users.noreply.github.com>`
  (GitHub login `lalderet`). Don't assume global git config has an identity.

## Known limitations (don't re-discover these as if new)

No auth, mock embeddings are semantically blind (hash-based, not real
similarity), no Alembic migrations, document processing is synchronous
(blocks the request), Next.js 14.2.18 has a known CVE (not yet patched — fine
for local/portfolio use, worth bumping before wider sharing), `yfinance` may
silently fall back to mock metrics if it can't reach the network.

## Running it

See root `README.md` for full setup. Quick version:
```
docker compose up -d db        # or a native Postgres 16+ with pgvector
cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload
cd frontend && npm install && npm run dev
```
