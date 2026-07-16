import { Card, CardTitle } from "@/components/ui/Card";
import { CompanyMetrics } from "@/lib/types";
import { formatCurrency, formatPercent } from "@/lib/utils";
import { MetricsChart } from "@/components/MetricsChart";

export function MetricsCards({ metrics }: { metrics: CompanyMetrics }) {
  const items: { label: string; value: string }[] = [
    { label: "Revenue", value: formatCurrency(metrics.revenue) },
    { label: "Revenue Growth", value: formatPercent(metrics.revenue_growth) },
    { label: "Gross Margin", value: formatPercent(metrics.gross_margin) },
    { label: "Operating Margin", value: formatPercent(metrics.operating_margin) },
    { label: "Net Income", value: formatCurrency(metrics.net_income) },
    { label: "Free Cash Flow", value: formatCurrency(metrics.free_cash_flow) },
  ];

  return (
    <Card>
      <div className="mb-1 flex items-center justify-between">
        <CardTitle className="mb-0">Financial Metrics</CardTitle>
        {metrics.is_mock && <span className="text-xs text-amber-400">mock data</span>}
      </div>
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-3">
        {items.map((item) => (
          <div key={item.label}>
            <div className="text-xs text-muted">{item.label}</div>
            <div className="text-base font-semibold">{item.value}</div>
          </div>
        ))}
      </div>
      <div className="mt-4 border-t border-border pt-4">
        <MetricsChart metrics={metrics} />
      </div>
    </Card>
  );
}
