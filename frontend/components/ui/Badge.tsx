import React from "react";
import { AlertTriangle, AlertCircle, CheckCircle2 } from "lucide-react";
import { cn } from "@/lib/utils";
import { RiskLevel } from "@/types";

interface RiskBadgeProps {
  level?: RiskLevel | string | null;
  className?: string;
  showIcon?: boolean;
}

export function RiskBadge({ level, className, showIcon = true }: RiskBadgeProps) {
  const normLevel = (level || "LOW").toUpperCase();

  if (normLevel === "HIGH") {
    return (
      <span
        className={cn(
          "inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-semibold bg-red-50 text-red-700 border border-red-200",
          className
        )}
      >
        {showIcon && <AlertTriangle className="w-3.5 h-3.5 text-red-600 shrink-0" />}
        <span>High Risk</span>
      </span>
    );
  }

  if (normLevel === "MEDIUM") {
    return (
      <span
        className={cn(
          "inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-semibold bg-amber-50 text-amber-800 border border-amber-200",
          className
        )}
      >
        {showIcon && <AlertCircle className="w-3.5 h-3.5 text-amber-600 shrink-0" />}
        <span>Moderate Risk</span>
      </span>
    );
  }

  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-semibold bg-emerald-50 text-emerald-800 border border-emerald-200",
        className
      )}
    >
      {showIcon && <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0" />}
      <span>Low Risk</span>
    </span>
  );
}

export function StatusBadge({ status, className }: { status: string; className?: string }) {
  const s = status.toUpperCase();
  let colors = "bg-slate-100 text-slate-700 border-slate-200";

  if (s === "ACTIVE" || s === "COMPLETED" || s === "VALIDATED") {
    colors = "bg-emerald-50 text-emerald-700 border-emerald-200";
  } else if (s === "IN_PROGRESS" || s === "PLANNED" || s === "PENDING") {
    colors = "bg-blue-50 text-blue-700 border-blue-200";
  } else if (s === "PROBATION" || s === "CANCELLED" || s === "ARCHIVED") {
    colors = "bg-slate-100 text-slate-600 border-slate-300";
  }

  return (
    <span className={cn("inline-flex items-center px-2 py-0.5 rounded text-xs font-medium border", colors, className)}>
      {status.replace("_", " ")}
    </span>
  );
}
