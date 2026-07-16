# FinSight AI — Product Requirements (v0.1 / MVP)

## Problem

Equity research analysts spend significant time manually reading filings,
transcripts, and presentations to answer specific questions, spot risks, and
draft memos. There is no lightweight, source-grounded tool that lets an
analyst upload a company's own documents and interrogate them directly,
with citations back to the source text.

## Goal

Build the foundation of an AI-powered investment research terminal:
per-company workspaces where a user can upload documents, ask
source-grounded research questions, generate structured risk signals, and
produce a first-draft investment memo — all traceable back to specific
document chunks.

## Users

- Individual investors / students doing equity research as a portfolio or
  learning project.
- (Future) buy-side analysts wanting a fast first-pass research assistant.

## Core User Flows (MVP)

1. **Create a workspace** — enter a ticker, land on `/company/{ticker}`.
   The workspace is created automatically if it doesn't exist yet.
2. **Upload documents** — PDF, TXT, or MD (10-Ks, 10-Qs, transcripts,
   presentations). Upload triggers extraction, chunking, embedding, and
   storage.
3. **Ask research questions** — company-scoped RAG chat. Answers cite the
   specific chunks used and say so explicitly when evidence is insufficient.
4. **Generate risk signals** — structured risks across a fixed taxonomy
   (revenue, margin, debt/liquidity, competitive, customer concentration,
   regulatory/legal, management uncertainty, demand, cash flow), each with
   severity, confidence, explanation, and evidence references.
5. **Generate an investment memo** — an 11-section structured memo built
   from retrieved chunks and existing risk signals.

## Non-Goals (explicitly out of scope for v0.1)

- SEC EDGAR automation / auto-fetching filings
- Real-time market data streaming
- Authentication / multi-user accounts
- Payments/billing
- Advanced valuation models (DCF, comps engines)
- Backtesting
- Production deployment / infra hardening
- Full MCP server implementation (stub only)
- Multi-agent orchestration

## Success Criteria for v0.1

- A user can go from "enter ticker" to "grounded answer with citations" in
  under a few minutes, entirely locally, with or without API keys.
- Every generated answer, risk signal, and memo is traceable to specific
  document chunks (or explicitly labeled as mock/demo output).
- The codebase is modular enough that swapping an embedding/LLM provider,
  adding a new risk category, or adding a new document type doesn't require
  touching unrelated code.

## Key Design Decisions

- **Provider abstraction over hard dependency**: embeddings and LLMs are
  behind interfaces (`EmbeddingProvider`, `LLMProvider`) with a mock
  fallback, so the app is fully runnable without any API key.
- **pgvector over a separate vector DB**: keeps the local stack to a single
  Postgres instance while still supporting real ANN-style similarity search.
- **Company-scoped retrieval**: every retrieval query is filtered by
  `company_id` so answers for one company can never leak chunks from another.
- **Explicit mock labeling**: any mock/demo output (no API key configured,
  or no documents yet) is clearly labeled in both the API response
  (`is_mock`) and the UI, never silently presented as real analysis.

## Roadmap (post-MVP)

See root `README.md` → "Future Roadmap" for the prioritized list.
