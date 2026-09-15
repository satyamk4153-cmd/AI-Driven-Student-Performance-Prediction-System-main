import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatScore(score?: number | null): string {
  if (score === undefined || score === null) return "N/A";
  return score.toFixed(1);
}

export function formatPercentage(pct?: number | null): string {
  if (pct === undefined || pct === null) return "N/A";
  return `${pct.toFixed(1)}%`;
}

export function formatGrade(grade?: string | null): string {
  return grade || "—";
}

export function formatDate(dateString?: string | null): string {
  if (!dateString) return "—";
  try {
    const d = new Date(dateString);
    return d.toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" });
  } catch {
    return dateString;
  }
}
