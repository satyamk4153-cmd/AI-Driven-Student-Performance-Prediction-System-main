import React from "react";
import { Info } from "lucide-react";
import { cn } from "@/lib/utils";

interface DisclaimerProps {
  className?: string;
  compact?: boolean;
}

export function InstitutionalDisclaimer({ className, compact = false }: DisclaimerProps) {
  if (compact) {
    return (
      <div className={cn("flex items-start gap-2 p-2.5 rounded bg-slate-50 border border-slate-200 text-xs text-slate-600", className)}>
        <Info className="w-4 h-4 text-slate-500 shrink-0 mt-0.5" />
        <p>
          <span className="font-semibold text-slate-700">Advisory Notice:</span> Projections are statistical estimates intended to support timely academic intervention. They do not determine grades or academic standing.
        </p>
      </div>
    );
  }

  return (
    <div className={cn("p-4 rounded-lg bg-slate-50 border border-slate-200 shadow-sm", className)}>
      <div className="flex items-start gap-3">
        <Info className="w-5 h-5 text-slate-600 shrink-0 mt-0.5" />
        <div className="text-xs text-slate-600 space-y-1">
          <p className="font-semibold text-slate-800 text-sm">
            Assistive Analytics & Ethical AI Disclaimer
          </p>
          <p>
            EduPredict provides prospective statistical predictions calculated from historical academic indicators to support faculty advisors and students. Predictions are <strong>not definitive judgments</strong> about a student’s capability, intellect, or future potential.
          </p>
          <p className="text-slate-500">
            Institutional policy strictly prohibits using model projections as automated grounds for disciplinary action, academic probation, or course exclusion. All intervention decisions remain at the discretion of qualified academic personnel.
          </p>
        </div>
      </div>
    </div>
  );
}
