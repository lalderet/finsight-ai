# FinSight MCP Server (Stub)

This package is a **placeholder** for a future Model Context Protocol (MCP)
server that would expose FinSight AI's research capabilities to MCP-compatible
clients (Claude Desktop, IDEs, other agents).

It is **not wired up yet**. Running `npm run dev` just prints the planned
tool/resource/prompt catalog to the console so the shape of the future
integration is documented and reviewable.

## Why MCP fits FinSight AI

FinSight's backend already exposes clean, single-purpose REST endpoints
(create workspace, upload document, retrieve evidence, ask a question,
generate risks, generate a memo, get metrics). MCP tools are a natural 1:1
wrapper around these endpoints, which means:

- An MCP client (e.g. Claude Desktop) could drive full equity research
  workflows against a user's own FinSight instance.
- Multi-step research (`equity_research_memo`, `risk_review`, etc.) can be
  expressed as MCP **prompts** that chain multiple tool calls.
- Company data (profile, documents, risks, memos, metrics) can be exposed as
  MCP **resources** for a client to read directly.

## Planned tools (`src/tools/tools.ts`)

| Tool | Backend endpoint |
|---|---|
| `create_company_workspace` | `POST /api/companies` |
| `upload_company_document` | `POST /api/companies/{ticker}/documents/upload` |
| `retrieve_company_evidence` | `POST /api/companies/{ticker}/research/retrieve` |
| `ask_company_question` | `POST /api/companies/{ticker}/research/ask` |
| `generate_risk_signals` | `POST /api/companies/{ticker}/risks/generate` |
| `generate_investment_memo` | `POST /api/companies/{ticker}/memos/generate` |
| `get_financial_metrics` | `GET /api/companies/{ticker}/metrics` |
| `compare_companies` | *(future, composed client-side)* |

## Planned resources (`src/resources/resources.ts`)

- `finsight://companies/{ticker}`
- `finsight://companies/{ticker}/documents`
- `finsight://companies/{ticker}/risks`
- `finsight://companies/{ticker}/memos`
- `finsight://companies/{ticker}/metrics`

## Planned prompts (`src/prompts/prompts.ts`)

- `equity_research_memo`
- `risk_review`
- `earnings_call_analysis`
- `stock_pitch_prep`
- `peer_comparison`

## Implementation plan (not yet done)

1. Add `@modelcontextprotocol/sdk`'s `Server` + a stdio or HTTP transport in
   `server.ts`.
2. Register each `ToolStub` as a real MCP tool with a Zod input schema and a
   handler that calls the FastAPI backend via `fetch`.
3. Register each `ResourceStub` as a real MCP resource handler.
4. Register each `PromptStub` as a real MCP prompt that composes tool calls.
5. Add an `MCP_BACKEND_URL` env var (defaults to `http://localhost:8000`).

## Local usage today

```bash
cd mcp-server
npm install
npm run dev   # prints the planned tool/resource/prompt catalog
```
