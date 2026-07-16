"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { isValidTicker, normalizeTicker } from "@/lib/utils";

const EXAMPLE_TICKERS = ["AAPL", "MSFT", "NVDA", "TSLA", "AMZN"];

export default function HomePage() {
  const router = useRouter();
  const [ticker, setTicker] = useState("");
  const [error, setError] = useState<string | null>(null);

  function goToWorkspace(value: string) {
    const clean = normalizeTicker(value);
    if (!clean) return;
    if (!isValidTicker(clean)) {
      setError(
        `"${value}" doesn't look like a ticker. Use 1-10 letters/numbers, e.g. AAPL or BRK.B -- not a company name.`
      );
      return;
    }
    setError(null);
    router.push(`/company/${clean}`);
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-3xl flex-col items-center justify-center px-6 text-center">
      <h1 className="text-4xl font-bold tracking-tight sm:text-5xl">
        FinSight <span className="text-primary">AI</span>
      </h1>
      <p className="mt-4 max-w-xl text-muted">
        An AI-powered investment research terminal. Upload company filings,
        ask source-grounded research questions, surface risk signals, and
        generate investment memos — all backed by retrieval-augmented
        generation over your own documents.
      </p>

      <form
        className="mt-10 flex w-full max-w-md gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          goToWorkspace(ticker);
        }}
      >
        <Input
          value={ticker}
          onChange={(e) => {
            setTicker(e.target.value);
            if (error) setError(null);
          }}
          placeholder="Enter a ticker (e.g. AAPL)"
          className="text-center"
          autoFocus
        />
        <Button type="submit">Start Research</Button>
      </form>

      {error && <p className="mt-3 max-w-md text-sm text-red-400">{error}</p>}

      <div className="mt-6 flex flex-wrap items-center justify-center gap-2">
        <span className="text-xs text-muted">Try:</span>
        {EXAMPLE_TICKERS.map((t) => (
          <button
            key={t}
            onClick={() => goToWorkspace(t)}
            className="rounded-full border border-border bg-surface px-3 py-1 text-xs text-muted hover:text-white hover:border-primary transition-colors"
          >
            {t}
          </button>
        ))}
      </div>
    </main>
  );
}
