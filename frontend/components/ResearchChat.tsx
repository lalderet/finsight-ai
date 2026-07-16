"use client";

import { useState } from "react";
import { Card, CardTitle } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Textarea } from "@/components/ui/Input";
import { api, ApiError } from "@/lib/api";
import { AskResponse } from "@/lib/types";

export function ResearchChat({ ticker }: { ticker: string }) {
  const [question, setQuestion] = useState("");
  const [history, setHistory] = useState<AskResponse[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleAsk() {
    if (!question.trim()) return;
    setBusy(true);
    setError(null);
    try {
      const res = await api.ask(ticker, question.trim());
      setHistory((prev) => [res, ...prev]);
      setQuestion("");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to get an answer.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <Card>
      <CardTitle>Research Chat</CardTitle>
      <div className="space-y-2">
        <Textarea
          rows={3}
          placeholder={`Ask a source-grounded question about ${ticker}...`}
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />
        <Button onClick={handleAsk} disabled={busy || !question.trim()}>
          {busy ? "Thinking..." : "Ask"}
        </Button>
        {error && <p className="text-xs text-red-400">{error}</p>}
      </div>

      <div className="mt-4 space-y-4">
        {history.map((item) => (
          <div key={item.answer_id} className="rounded-md border border-border p-3">
            <p className="text-sm font-medium text-primary">Q: {item.question}</p>
            {item.is_mock && (
              <p className="mt-1 text-xs text-amber-400">mock answer — no LLM configured</p>
            )}
            <p className="mt-2 whitespace-pre-wrap text-sm text-white">{item.answer}</p>
            {item.confidence_score !== null && (
              <p className="mt-2 text-xs text-muted">
                Confidence: {(item.confidence_score * 100).toFixed(0)}%
              </p>
            )}
            {item.citations.length > 0 && (
              <div className="mt-3 space-y-2">
                <p className="text-xs font-semibold text-muted uppercase">Sources</p>
                {item.citations.map((c) => (
                  <div key={c.chunk_id} className="rounded bg-background p-2 text-xs text-muted">
                    <span className="text-white">{c.document_title}</span>
                    {c.page_number ? ` · p.${c.page_number}` : ""} · similarity{" "}
                    {(c.similarity * 100).toFixed(0)}%
                    <p className="mt-1 line-clamp-3">{c.snippet}</p>
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </Card>
  );
}
