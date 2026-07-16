"use client";

import { useEffect, useState, useCallback } from "react";
import Link from "next/link";
import { api, ApiError } from "@/lib/api";
import {
  Company,
  CompanyMetrics,
  DocumentRecord,
  InvestmentMemo,
  RiskSignal,
} from "@/lib/types";
import { CompanyHeader } from "@/components/CompanyHeader";
import { MarketSnapshotCards } from "@/components/MarketSnapshotCards";
import { MetricsCards } from "@/components/MetricsCards";
import { DocumentUpload } from "@/components/DocumentUpload";
import { DocumentList } from "@/components/DocumentList";
import { ResearchChat } from "@/components/ResearchChat";
import { RiskPanel } from "@/components/RiskPanel";
import { MemoPanel } from "@/components/MemoPanel";
import { isValidTicker, normalizeTicker } from "@/lib/utils";

// The dynamic segment can arrive still percent-encoded (e.g. a ticker typed
// with a space becomes "APEX%20CLOUD" in the URL) -- decode defensively
// before normalizing/validating so we never send a mangled ticker to the API.
function decodeTickerParam(raw: string): string {
  try {
    return decodeURIComponent(raw);
  } catch {
    return raw;
  }
}

export default function CompanyWorkspacePage({
  params,
}: {
  params: { ticker: string };
}) {
  const ticker = normalizeTicker(decodeTickerParam(params.ticker));
  const tickerIsValid = isValidTicker(ticker);

  const [company, setCompany] = useState<Company | null>(null);
  const [metrics, setMetrics] = useState<CompanyMetrics | null>(null);
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);
  const [risks, setRisks] = useState<RiskSignal[]>([]);
  const [memos, setMemos] = useState<InvestmentMemo[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshDocuments = useCallback(async () => {
    const docs = await api.listDocuments(ticker);
    setDocuments(docs);
  }, [ticker]);

  useEffect(() => {
    if (!tickerIsValid) {
      setLoading(false);
      return;
    }

    let cancelled = false;

    async function load() {
      setLoading(true);
      setError(null);
      try {
        let comp: Company;
        try {
          comp = await api.getCompany(ticker);
        } catch (err) {
          if (err instanceof ApiError && err.status === 404) {
            comp = await api.createCompany({ ticker, name: ticker });
          } else {
            throw err;
          }
        }
        if (cancelled) return;
        setCompany(comp);

        const [metricsRes, docsRes, risksRes, memosRes] = await Promise.all([
          api.getMetrics(ticker),
          api.listDocuments(ticker),
          api.listRisks(ticker),
          api.listMemos(ticker),
        ]);
        if (cancelled) return;
        setMetrics(metricsRes);
        setDocuments(docsRes);
        setRisks(risksRes);
        setMemos(memosRes);
      } catch (err) {
        if (!cancelled) {
          setError(
            err instanceof ApiError
              ? err.message
              : "Failed to load workspace. Is the backend running?"
          );
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load();
    return () => {
      cancelled = true;
    };
  }, [ticker, tickerIsValid]);

  if (!tickerIsValid) {
    return (
      <main className="mx-auto max-w-6xl px-6 py-10">
        <Link href="/" className="text-sm text-primary">
          &larr; Back
        </Link>
        <p className="mt-4 text-red-400">
          "{ticker}" doesn't look like a valid ticker (1-10 letters/numbers,
          optionally with a "." or "-" share-class suffix, e.g. AAPL or
          BRK.B). No workspace was created for it.
        </p>
      </main>
    );
  }

  if (loading) {
    return (
      <main className="mx-auto max-w-6xl px-6 py-10">
        <p className="text-muted">Loading {ticker} workspace...</p>
      </main>
    );
  }

  if (error || !company) {
    return (
      <main className="mx-auto max-w-6xl px-6 py-10">
        <Link href="/" className="text-sm text-primary">
          &larr; Back
        </Link>
        <p className="mt-4 text-red-400">{error ?? "Company not found."}</p>
      </main>
    );
  }

  return (
    <main className="mx-auto max-w-6xl px-6 py-8">
      <Link href="/" className="text-sm text-muted hover:text-white">
        &larr; Back to home
      </Link>

      <div className="mt-4 space-y-6">
        <CompanyHeader company={company} />

        {metrics && (
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <MarketSnapshotCards metrics={metrics} />
            <MetricsCards metrics={metrics} />
          </div>
        )}

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <DocumentUpload ticker={ticker} onUploaded={refreshDocuments} />
          <DocumentList documents={documents} />
        </div>

        <ResearchChat ticker={ticker} />

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <RiskPanel ticker={ticker} initialRisks={risks} />
          <MemoPanel ticker={ticker} initialMemo={memos[0] ?? null} />
        </div>
      </div>
    </main>
  );
}
