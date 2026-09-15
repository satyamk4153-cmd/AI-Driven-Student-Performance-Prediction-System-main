"use client";

import React, { useState, useEffect } from "react";
import { CheckSquare, Calendar, UserCheck, Clock } from "lucide-react";
import { Navbar } from "@/components/layout/Navbar";
import { Sidebar } from "@/components/layout/Sidebar";
import { StatusBadge, RiskBadge } from "@/components/ui/Badge";
import { InstitutionalDisclaimer } from "@/components/common/InstitutionalDisclaimer";
import { api } from "@/lib/api";
import { Intervention } from "@/types";

export default function StudentInterventionsPage() {
  const [interventions, setInterventions] = useState<Intervention[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.interventions
      .list()
      .then((res) => setInterventions(res.items || []))
      .catch((err) => console.error("Failed to load interventions:", err))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />
      <div className="flex flex-1">
        <Sidebar role="STUDENT" />
        <main className="flex-1 p-6 lg:p-8 max-w-5xl mx-auto w-full space-y-6">
          <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs">
            <h1 className="text-xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
              <CheckSquare className="w-5 h-5 text-slate-700" />
              Academic Support & Intervention Plans
            </h1>
            <p className="text-xs text-slate-500 mt-1">
              Personalized tutoring, advisory consultations, and study recovery plans established with your faculty mentors.
            </p>
          </div>

          {loading ? (
            <div className="p-8 text-center text-xs text-slate-400">Loading academic support records...</div>
          ) : interventions.length === 0 ? (
            <div className="bg-white rounded-lg border border-slate-200 p-8 text-center shadow-xs">
              <p className="text-sm font-semibold text-slate-800">No Active Interventions</p>
              <p className="text-xs text-slate-500 mt-1 max-w-sm mx-auto">
                You currently do not have any mandatory academic intervention plans. Maintain your current study routine and lecture attendance.
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              {interventions.map((inv) => (
                <div key={inv.id} className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-3 mb-4">
                    <div>
                      <div className="flex items-center gap-2">
                        <h3 className="text-sm font-bold text-slate-900">{inv.title}</h3>
                        <StatusBadge status={inv.status} />
                      </div>
                      <p className="text-xs text-slate-500 mt-0.5">
                        Type: {inv.intervention_type.replace("_", " ")} • Assigned Mentor: {inv.assigned_faculty_name}
                      </p>
                    </div>

                    <div className="text-xs text-slate-500 flex items-center gap-4">
                      <span className="flex items-center gap-1.5">
                        <Calendar className="w-3.5 h-3.5 text-slate-400" />
                        Started: {inv.start_date}
                      </span>
                      <span className="flex items-center gap-1.5 font-medium text-slate-700">
                        <Clock className="w-3.5 h-3.5 text-slate-400" />
                        Target: {inv.target_date}
                      </span>
                    </div>
                  </div>

                  <p className="text-xs text-slate-700 leading-relaxed">{inv.description}</p>

                  {/* Outcome report if completed */}
                  {inv.outcome && (
                    <div className="mt-4 p-4 rounded-md bg-emerald-50/60 border border-emerald-200 text-xs space-y-2">
                      <div className="flex items-center justify-between font-bold text-emerald-900">
                        <span>Documented Outcome Evaluation</span>
                        <span>Score Gain: +{inv.outcome.score_improvement} pts</span>
                      </div>
                      <p className="text-slate-700">{inv.outcome.faculty_assessment}</p>
                      <div className="flex items-center gap-4 text-slate-600 text-[11px] pt-1">
                        <span>Post-Intervention Score: {inv.outcome.post_score}</span>
                        <span>Post-Intervention Attendance: {inv.outcome.post_attendance}%</span>
                        <div className="flex items-center gap-1">
                          <span>Risk Shift:</span>
                          <RiskBadge level={inv.outcome.post_risk} showIcon={false} />
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}

          <InstitutionalDisclaimer compact />
        </main>
      </div>
    </div>
  );
}
