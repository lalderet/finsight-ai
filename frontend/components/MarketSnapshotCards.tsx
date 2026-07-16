import { Card, CardTitle } from "@/components/ui/Card";
import { CompanyMetrics } from "@/lib/types";
import { formatCurrency } from "@/lib/utils";

export function MarketSnapshotCards({ metrics }: { metrics: CompanyMetrics }) {
  const items: { label: string; value: string }[] = [
    { label: "Stock Price", value: metrics.stock_price ? `$${metrics.stock_price.toFixed(2)}` : "—" },
    { label: "Market Cap", value: formatCurrency(metrics.market_cap) },
    { label: "Cash", value: formatCurrency(metrics.cash) },
    { label: "Debt", value: formatCurrency(metrics.debt) },
  ];

  return (
    <Card>
      <div className="mb-1 flex items-center justify-between">
        <CardTitle className="mb-0">Market Snapshot</CardTitle>
        {metrics.is_mock && <span className="text-xs text-amber-400">mock data</span>}
      </div>
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        {items.map((item) => (
          <div key={item.label}>
            <div className="text-xs text-muted">{item.label}</div>
            <div className="text-base font-semibold">{item.value}</div>
          </div>
        ))}
      </div>
    </Card>
  );
}
