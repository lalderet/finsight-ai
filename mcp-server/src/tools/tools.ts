/**
 * Placeholder MCP tool definitions for FinSight AI.
 *
 * These describe the *intended* tool surface once the MCP server is wired
 * up to the FastAPI backend (see mcp-server/README.md). Each entry documents
 * the name, purpose, and expected input/output shape so a future
 * implementation (or another AI agent) can wire them up quickly by calling
 * the corresponding FinSight REST endpoint.
 */

export interface ToolStub {
  name: string;
  description: string;
  inputShape: Record<string, string>;
  backendEndpoint: string;
}

export const TOOL_STUBS: ToolStub[] = [
  {
    name: "create_company_workspace",
    description: "Create (or fetch) a company research workspace for a given ticker.",
    inputShape: { ticker: "string", name: "string?" },
    backendEndpoint: "POST /api/companies",
  },
  {
    name: "upload_company_document",
    description: "Upload a filing/transcript/presentation for a company and queue it for processing.",
    inputShape: { ticker: "string", file: "binary", title: "string?", document_type: "string?" },
    backendEndpoint: "POST /api/companies/{ticker}/documents/upload",
  },
  {
    name: "retrieve_company_evidence",
    description: "Run a company-scoped vector search and return the top matching source chunks.",
    inputShape: { ticker: "string", query: "string", top_k: "number?" },
    backendEndpoint: "POST /api/companies/{ticker}/research/retrieve",
  },
  {
    name: "ask_company_question",
    description: "Ask a source-grounded research question about a company and get a cited answer.",
    inputShape: { ticker: "string", question: "string", top_k: "number?" },
    backendEndpoint: "POST /api/companies/{ticker}/research/ask",
  },
  {
    name: "generate_risk_signals",
    description: "Generate structured, evidence-backed risk signals for a company.",
    inputShape: { ticker: "string", top_k: "number?" },
    backendEndpoint: "POST /api/companies/{ticker}/risks/generate",
  },
  {
    name: "generate_investment_memo",
    description: "Generate a structured investment memo for a company from its documents and risk signals.",
    inputShape: { ticker: "string", top_k: "number?" },
    backendEndpoint: "POST /api/companies/{ticker}/memos/generate",
  },
  {
    name: "get_financial_metrics",
    description: "Fetch basic financial metrics (price, margins, cash, debt, FCF) for a company.",
    inputShape: { ticker: "string" },
    backendEndpoint: "GET /api/companies/{ticker}/metrics",
  },
  {
    name: "compare_companies",
    description:
      "(Future) Compare metrics, risks, and memo highlights across multiple tickers. " +
      "Not yet backed by a REST endpoint -- will likely aggregate several " +
      "get_financial_metrics + generate_risk_signals calls.",
    inputShape: { tickers: "string[]" },
    backendEndpoint: "N/A -- composed client-side from other endpoints",
  },
];
