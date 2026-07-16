"use client";

import { useState } from "react";
import { Card, CardTitle } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { api, ApiError } from "@/lib/api";
import { InvestmentMemo } from "@/lib/types";

export function MemoPanel({
  ticker,
  initialMemo,
}: {
  ticker: string;
  initialMemo: InvestmentMemo | null;
}) {
  const [memo, setMemo] = useState<InvestmentMemo | null>(initialMemo);
  const [busy, setBusy] = useState(false);
  const [isMock, setIsMock] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  async function handleGenerate() {
    setBusy(true);
    setError(null);
    try {
      const res = await api.generateMemo(ticker);
      setMemo(res.memo);
      setIsMock(res.is_mock);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to generate memo.");
    } finally {
      setBusy(false);
    }
  }

  async function handleCopy() {
    if (!memo) return;
    await navigator.clipboard.writeText(memo.memo_text);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  }

  return (
    <Card>
      <div className="mb-3 flex items-center justify-between">
        <CardTitle className="mb-0">Investment Memo</CardTitle>
        <div className="flex gap-2">
          {memo && (
            <Button onClick={handleCopy} variant="ghost">
              {copied ? "Copied!" : "Copy"}
            </Button>
          )}
          <Button onClick={handleGenerate} disabled={busy} variant="secondary">
            {busy ? "Generating..." : "Generate Memo"}
          </Button>
        </div>
      </div>
      {isMock && <p className="mb-2 text-xs text-amber-400">mock memo — no LLM configured</p>}
      {error && <p className="mb-2 text-xs text-red-400">{error}</p>}

      {!memo ? (
        <p className="text-sm text-muted">No memo generated yet. Click "Generate Memo".</p>
      ) : (
        <div className="max-h-[600px] overflow-y-auto rounded-md border border-border bg-background p-4">
          <h4 className="mb-2 text-sm font-semibold">{memo.memo_title}</h4>
          <pre className="whitespace-pre-wrap font-sans text-sm text-white">
            {memo.memo_text}
          </pre>
        </div>
      )}
    </Card>
  );
}
