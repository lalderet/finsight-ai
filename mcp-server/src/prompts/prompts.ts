/**
 * Placeholder MCP prompt templates for FinSight AI.
 *
 * These describe reusable analyst workflows that an MCP client could invoke
 * as guided multi-step prompts once implemented (likely composing several
 * tools from tools.ts).
 */

export interface PromptStub {
  name: string;
  description: string;
  intendedFlow: string[];
}

export const PROMPT_STUBS: PromptStub[] = [
  {
    name: "equity_research_memo",
    description: "Produce a full investment memo for a ticker, generating risks first if needed.",
    intendedFlow: [
      "create_company_workspace",
      "retrieve_company_evidence (broad query)",
      "generate_risk_signals",
      "generate_investment_memo",
    ],
  },
  {
    name: "risk_review",
    description: "Focused deep-dive on a company's current risk signals with supporting evidence.",
    intendedFlow: ["generate_risk_signals", "retrieve_company_evidence (per risk category)"],
  },
  {
    name: "earnings_call_analysis",
    description: "Summarize management tone, guidance, and Q&A themes from an uploaded earnings transcript.",
    intendedFlow: [
      "upload_company_document (document_type=earnings_transcript)",
      "ask_company_question (targeted prompts about guidance/tone/Q&A)",
    ],
  },
  {
    name: "stock_pitch_prep",
    description: "Assemble thesis, catalysts, and key risks into a condensed pitch outline.",
    intendedFlow: [
      "ask_company_question (thesis)",
      "generate_risk_signals",
      "get_financial_metrics",
    ],
  },
  {
    name: "peer_comparison",
    description: "Compare metrics and risk profiles across a small set of peer tickers.",
    intendedFlow: ["compare_companies"],
  },
];
