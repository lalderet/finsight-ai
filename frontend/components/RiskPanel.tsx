"use client";

import { useState } from "react";
import { Card, CardTitle } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { api, ApiError } from "@/lib/api";
import { RiskSignal } from "@/lib/types";

export function RiskPanel({
  ticker,
  initialRisks,
}: {
  ticker: string;
  initialRisks: RiskSignal[];
}) {
  const [risks, setRisks] = useState<RiskSignal[]>(initialRisks);
  const [busy, setBusy] = useState(false);
  const [isMock, setIsMock] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleGenerate() {
    setBusy(true);
    setError(null);
    try {
      const res = await api.generateRisks(ticker);
      setRisks(res.risks);
      setIsMock(res.is_mock);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to generate risks.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <Card>
      <div className="mb-3 flex items-center justify-between">
        <CardTitle className="mb-0">Risk Signals</CardTitle>
        <Button onClick={handleGenerate} disabled={busy} variant="secondary">
          {busy ? "Generating..." : "Generate Risks"}
        </Button>
      </div>
      {isMock && <p className="mb-2 text-xs text-amber-400">mock risks — no LLM configured</p>}
      {error && <p className="mb-2 text-xs text-red-400">{error}</p>}

      {risks.length === 0 ? (
        <p className="text-sm text-muted">No risk signals yet. Click "Generate Risks".</p>
      ) : (
        <div className="space-y-3">
          {risks.map((risk) => (
            <div key={risk.id} className="rounded-md border border-border p-3">
              <div className="flex items-center justify-between gap-2">
                <span className="text-sm font-medium">{risk.risk_name}</span>
                <Badge tone={risk.severity}>{risk.severity}</Badge>
              </div>
              <div className="mt-1 text-xs text-muted">{risk.category}</div>
              <p className="mt-2 text-sm text-white">{risk.explanation}</p>
              <div className="mt-2 flex items-center justify-between text-xs text-muted">
                <span>
                  Confidence:{" "}
                  {risk.confidence_score !== null
                    ? `${(risk.confidence_score * 100).toFixed(0)}%`
                    : "—"}
                </span>
                <span>{risk.evidence_chunk_ids?.length ?? 0} evidence chunk(s)</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </Card>
  );
}
