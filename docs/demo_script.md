# FinSight AI — Demo Script

A ~5 minute walkthrough of the core MVP flow.

## 0. Prerequisites

```bash
docker compose up -d db
cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload
cd frontend && npm install && npm run dev
```

No API keys are required — the app runs fully on mock embeddings/LLM
responses out of the box. Set `OPENAI_API_KEY`/`ANTHROPIC_API_KEY` and the
matching `EMBEDDING_PROVIDER`/`LLM_PROVIDER` in `.env` for real output.

## 1. Start the app

Open `http://localhost:3000`. You'll see the FinSight AI home page with a
ticker input and a few example tickers.

## 2. Enter a ticker

Type a ticker (e.g. `AAPL`) and click **Start Research** — or click one of
the example ticker chips. This creates a company workspace and takes you to
`/company/AAPL`. Financial metrics (mock or real via yfinance) load
immediately.

## 3. Upload a document

In the **Upload Document** panel:
1. Choose a PDF, TXT, or MD file (a 10-K excerpt, earnings transcript, etc.).
2. Optionally set a title and document type (e.g. `10-K`).
3. Click **Upload & Process**.

Watch the status line move through uploading → processing → "N chunks
created." The document appears in the **Documents** list with a `processed`
badge.

## 4. Ask a research question

In the **Research Chat** panel, ask something specific to the uploaded
document, e.g. *"What did the company say about gross margin trends?"*.
Click **Ask**. The answer appears with:
- The generated (or mock-labeled) answer text.
- A confidence score.
- Source snippets it cites, each showing the document title, page number,
  and similarity score.

## 5. Generate risk signals

In the **Risk Signals** panel, click **Generate Risks**. Structured risk
cards appear, each with a category, severity badge, confidence score,
explanation, and evidence chunk count. Without an LLM key configured, these
are clearly labeled `[MOCK/DEMO]`.

## 6. Generate an investment memo

In the **Investment Memo** panel, click **Generate Memo**. A structured memo
appears covering all 11 sections (executive summary through source
references), using the uploaded document's chunks and the risk signals just
generated. Use **Copy** to copy the memo text.

## 7. Wrap-up talking points

- Everything is scoped per-company — retrieval never crosses tickers.
- The app runs fully offline/mock, but the provider abstractions
  (`services/embeddings`, `services/rag`) mean flipping to real OpenAI/
  Anthropic output is a `.env` change, not a code change.
- The `evals/` folder demonstrates retrieval quality is a first-class
  concern, not an afterthought.
- `mcp-server/` documents how this becomes agent-callable next.
