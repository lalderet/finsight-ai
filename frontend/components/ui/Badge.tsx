import { HTMLAttributes } from "react";
import { cn } from "@/lib/utils";

const SEVERITY_COLORS: Record<string, string> = {
  Low: "bg-emerald-500/15 text-emerald-400 border-emerald-500/30",
  Medium: "bg-amber-500/15 text-amber-400 border-amber-500/30",
  High: "bg-red-500/15 text-red-400 border-red-500/30",
};

interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  tone?: "Low" | "Medium" | "High" | "default";
}

export function Badge({ className, tone = "default", ...props }: BadgeProps) {
  const toneClass =
    tone !== "default"
      ? SEVERITY_COLORS[tone]
      : "bg-white/10 text-white border-white/20";

  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium",
        toneClass,
        className
      )}
      {...props}
    />
  );
}
