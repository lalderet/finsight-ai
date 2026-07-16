export function cn(...classes: (string | false | null | undefined)[]): string {
  return classes.filter(Boolean).join(" ");
}

export function formatCurrency(value: number | null | undefined): string {
  if (value === null || value === undefined) return "—";
  const abs = Math.abs(value);
  if (abs >= 1e9) return `$${(value / 1e9).toFixed(2)}B`;
  if (abs >= 1e6) return `$${(value / 1e6).toFixed(2)}M`;
  return `$${value.toFixed(2)}`;
}

export function formatPercent(value: number | null | undefined): string {
  if (value === null || value === undefined) return "—";
  return `${(value * 100).toFixed(1)}%`;
}

// Mirrors backend/app/core/validation.py's TICKER_PATTERN. Real tickers are
// short and alphanumeric, occasionally with a dot/hyphen share-class suffix
// (e.g. BRK.B) -- this rejects spaces and other characters that indicate a
// company name (rather than a ticker) was typed into the field.
const TICKER_PATTERN = /^[A-Z0-9]{1,10}([.-][A-Z0-9]{1,4})?$/;

export function normalizeTicker(raw: string): string {
  return raw.trim().toUpperCase();
}

export function isValidTicker(raw: string): boolean {
  return TICKER_PATTERN.test(normalizeTicker(raw));
}
