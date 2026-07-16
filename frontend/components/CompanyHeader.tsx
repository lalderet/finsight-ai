import { Company } from "@/lib/types";

export function CompanyHeader({ company }: { company: Company }) {
  return (
    <div className="border-b border-border pb-4">
      <div className="flex items-baseline gap-3">
        <h1 className="text-2xl font-bold">{company.name}</h1>
        <span className="rounded bg-surface px-2 py-0.5 text-sm font-mono text-primary">
          {company.ticker}
        </span>
      </div>
      <p className="mt-1 text-sm text-muted">
        {[company.sector, company.industry].filter(Boolean).join(" · ") ||
          "Sector / industry not set"}
      </p>
      {company.description && (
        <p className="mt-2 max-w-3xl text-sm text-muted">{company.description}</p>
      )}
    </div>
  );
}
