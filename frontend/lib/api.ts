import type {
  AskResponse,
  Company,
  CompanyMetrics,
  DocumentProcessResponse,
  DocumentRecord,
  DocumentUploadResponse,
  InvestmentMemo,
  MemoGenerateResponse,
  RiskGenerateResponse,
  RiskSignal,
  SourceSnippet,
} from "./types";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      ...(options?.body && !(options.body instanceof FormData)
        ? { "Content-Type": "application/json" }
        : {}),
      ...options?.headers,
    },
  });

  if (!res.ok) {
    const detail = await res.text().catch(() => res.statusText);
    throw new ApiError(res.status, detail || `Request to ${path} failed`);
  }

  return (await res.json()) as T;
}

export const api = {
  health: () => request<{ status: string }>("/api/health"),

  createCompany: (payload: {
    ticker: string;
    name: string;
    sector?: string;
    industry?: string;
    description?: string;
  }) =>
    request<Company>("/api/companies", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getCompany: (ticker: string) =>
    request<Company>(`/api/companies/${ticker}`),

  listDocuments: (ticker: string) =>
    request<DocumentRecord[]>(`/api/companies/${ticker}/documents`),

  uploadDocument: (
    ticker: string,
    file: File,
    title: string,
    documentType: string
  ) => {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("title", title);
    formData.append("document_type", documentType);
    return request<DocumentUploadResponse>(
      `/api/companies/${ticker}/documents/upload`,
      { method: "POST", body: formData }
    );
  },

  processDocument: (documentId: string) =>
    request<DocumentProcessResponse>(`/api/documents/${documentId}/process`, {
      method: "POST",
    }),

  retrieve: (ticker: string, query: string, topK?: number) =>
    request<{ query: string; results: SourceSnippet[] }>(
      `/api/companies/${ticker}/research/retrieve`,
      { method: "POST", body: JSON.stringify({ query, top_k: topK }) }
    ),

  ask: (ticker: string, question: string, topK?: number) =>
    request<AskResponse>(`/api/companies/${ticker}/research/ask`, {
      method: "POST",
      body: JSON.stringify({ question, top_k: topK }),
    }),

  generateRisks: (ticker: string, topK?: number) =>
    request<RiskGenerateResponse>(`/api/companies/${ticker}/risks/generate`, {
      method: "POST",
      body: JSON.stringify({ top_k: topK }),
    }),

  listRisks: (ticker: string) =>
    request<RiskSignal[]>(`/api/companies/${ticker}/risks`),

  generateMemo: (ticker: string, topK?: number) =>
    request<MemoGenerateResponse>(`/api/companies/${ticker}/memos/generate`, {
      method: "POST",
      body: JSON.stringify({ top_k: topK }),
    }),

  listMemos: (ticker: string) =>
    request<InvestmentMemo[]>(`/api/companies/${ticker}/memos`),

  getMetrics: (ticker: string) =>
    request<CompanyMetrics>(`/api/companies/${ticker}/metrics`),
};

export { ApiError };
