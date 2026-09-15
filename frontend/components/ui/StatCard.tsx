import React from "react";
import { cn } from "@/lib/utils";

interface StatCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon?: React.ReactNode;
  trend?: {
    value: string;
    isPositive?: boolean;
  };
  className?: string;
  badge?: React.ReactNode;
}

export function StatCard({
  title,
  value,
  subtitle,
  icon,
  trend,
  className,
  badge
}: StatCardProps) {
  return (
    <div className={cn("bg-white rounded-lg border border-slate-200 p-5 shadow-sm hover:border-slate-300 transition-colors", className)}>
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">{title}</span>
        {icon && <div className="p-2 rounded-md bg-slate-50 border border-slate-100 text-slate-600">{icon}</div>}
      </div>
      <div className="mt-2 flex items-baseline gap-2">
        <span className="text-2xl font-bold tracking-tight text-slate-900">{value}</span>
        {badge}
      </div>
      {(subtitle || trend) && (
        <div className="mt-2 flex items-center gap-2 text-xs text-slate-500">
          {trend && (
            <span className={cn("font-medium", trend.isPositive ? "text-emerald-700" : "text-amber-700")}>
              {trend.value}
            </span>
          )}
          {subtitle && <span>{subtitle}</span>}
        </div>
      )}
    </div>
  );
}
