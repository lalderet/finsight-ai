"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { CompanyMetrics } from "@/lib/types";

/**
 * Simple bar comparison of growth/margin percentages. There's no time-series
 * data in the MVP metrics model, so this intentionally shows one snapshot in
 * period rather than a trend line -- swap for a line chart once historical
 * metrics are tracked.
 */
export function MetricsChart({ metrics }: { metrics: CompanyMetrics }) {
  const data = [
    { name: "Revenue Growth", value: pct(metrics.revenue_growth) },
    { name: "Gross Margin", value: pct(metrics.gross_margin) },
    { name: "Operating Margin", value: pct(metrics.operating_margin) },
  ];

  const hasData = data.some((d) => d.value !== null);
  if (!hasData) return null;

  return (
    <div>
      <div className="mb-2 text-xs font-semibold uppercase tracking-wide text-muted">
        Growth &amp; Margin (%)
      </div>
      <ResponsiveContainer width="100%" height={160}>
        <BarChart data={data} margin={{ top: 4, right: 8, left: -20, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#232b36" />
          <XAxis dataKey="name" tick={{ fill: "#8b96a5", fontSize: 11 }} axisLine={{ stroke: "#232b36" }} />
          <YAxis tick={{ fill: "#8b96a5", fontSize: 11 }} axisLine={{ stroke: "#232b36" }} />
          <Tooltip
            contentStyle={{ background: "#121821", border: "1px solid #232b36", fontSize: 12 }}
            formatter={(value: number) => [`${value.toFixed(1)}%`, "Value"]}
          />
          <Bar dataKey="value" fill="#3b82f6" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

function pct(value: number | null): number | null {
  if (value === null || value === undefined) return null;
  return Math.round(value * 1000) / 10;
}
