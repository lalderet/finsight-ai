export interface Company {
  id: string;
  ticker: string;
  name: string;
  sector: string | null;
  industry: string | null;
  description: string | null;
  market_cap: number | null;
  created_at: string;
  updated_at: string | null;
}

export interface DocumentRecord {
  id: string;
  company_id: string;
  title: string;
  document_type: string;
  source_url: string | null;
  file_path: string | null;
  filing_date: string | null;
  fiscal_period: string | null;
  status: "pending" | "processing" | "processed" | "failed";
  created_at: string;
}

export interface DocumentUploadResponse {
  document: DocumentRecord;
  message: string;
}

export interface DocumentProcessResponse {
  document_id: string;
  status: string;
  chunk_count: number;
  message: string;
}

export interface SourceSnippet {
  chunk_id: string;
  document_id: string;
  document_title: string;
  chunk_index: number;
  section_title: string | null;
  page_number: number | null;
  snippet: string;
  similarity: number;
}

export interface AskResponse {
  question_id: string;
  answer_id: string;
  question: string;
  answer: string;
  citations: SourceSnippet[];
  confidence_score: number | null;
  is_mock: boolean;
  created_at: string;
}

export interface RiskSignal {
  id: string;
  company_id: string;
  risk_name: string;
  category: string;
  severity: "Low" | "Medium" | "High";
  confidence_score: number | null;
  explanation: string;
  evidence_chunk_ids: string[] | null;
  created_at: string;
}

export interface RiskGenerateResponse {
  company_id: string;
  risks: RiskSignal[];
  is_mock: boolean;
}

export interface InvestmentMemo {
  id: string;
  company_id: string;
  memo_title: string;
  memo_text: string;
  cited_chunk_ids: string[] | null;
  created_at: string;
  updated_at: string | null;
}

export interface MemoGenerateResponse {
  memo: InvestmentMemo;
  is_mock: boolean;
}

export interface CompanyMetrics {
  ticker: string;
  stock_price: number | null;
  market_cap: number | null;
  revenue: number | null;
  revenue_growth: number | null;
  gross_margin: number | null;
  operating_margin: number | null;
  net_income: number | null;
  cash: number | null;
  debt: number | null;
  free_cash_flow: number | null;
  is_mock: boolean;
  source: string;
}
