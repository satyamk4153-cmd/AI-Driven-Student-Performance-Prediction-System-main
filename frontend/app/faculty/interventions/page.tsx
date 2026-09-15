"use client";

import React, { useState, useEffect } from "react";
import { CheckSquare, PlusCircle, Calendar, UserCheck, CheckCircle2, Search } from "lucide-react";
import { Navbar } from "@/components/layout/Navbar";
import { Sidebar } from "@/components/layout/Sidebar";
import { StatusBadge, RiskBadge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Modal } from "@/components/ui/Modal";
import { InstitutionalDisclaimer } from "@/components/common/InstitutionalDisclaimer";
import { api } from "@/lib/api";
import { Intervention } from "@/types";

export default function FacultyInterventionsManagerPage() {
  const [interventions, setInterventions] = useState<Intervention[]>([]);
  const [statusFilter, setStatusFilter] = useState("");
  const [loading, setLoading] = useState(true);

  // Outcome recording modal
  const [selectedInv, setSelectedInv] = useState<Intervention | null>(null);
  const [postScore, setPostScore] = useState<number>(68);
  const [postAttendance, setPostAttendance] = useState<number>(82);
  const [postRisk, setPostRisk] = useState<string>("LOW");
  const [assessmentNotes, setAssessmentNotes] = useState("");
  const [modalLoading, setModalLoading] = useState(false);

  const fetchInterventions = () => {
    setLoading(true);
    const params = new URLSearchParams();
    if (statusFilter) params.append("status", statusFilter);

    api.interventions
      .list(params.toString())
      .then((res) => setInterventions(res.items || []))
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchInterventions();
  }, [statusFilter]);

  const handleRecordOutcome = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedInv) return;
    setModalLoading(true);
    try {
      await api.interventions.recordOutcome(selectedInv.id, {
        post_score: Number(postScore),
        post_attendance: Number(postAttendance),
        post_risk: postRisk,
        faculty_assessment: assessmentNotes,
      });
      setSelectedInv(null);
      fetchInterventions();
    } catch (err) {
      console.error(err);
    } finally {
      setModalLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />

      <div className="flex flex-1">
        <Sidebar role="FACULTY" />

        <main className="flex-1 p-6 lg:p-8 max-w-7xl mx-auto w-full space-y-6">
          <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h1 className="text-xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
                <CheckSquare className="w-5 h-5 text-slate-700" />
                Intervention Management & Outcome Tracking
              </h1>
              <p className="text-xs text-slate-500 mt-1">
                Track assigned academic recovery protocols, monitor student engagement, and evaluate post-intervention outcome metrics.
              </p>
            </div>
          </div>

          {/* Filter Bar */}
          <div className="bg-white rounded-lg border border-slate-200 p-4 shadow-xs flex items-center justify-between text-xs">
            <div className="flex items-center gap-2">
              <span className="font-semibold text-slate-500">Filter by Status:</span>
              <select
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="px-2.5 py-1.5 rounded border border-slate-300 bg-white font-medium text-slate-700"
              >
                <option value="">All Statuses</option>
                <option value="PLANNED">Planned</option>
                <option value="IN_PROGRESS">In Progress</option>
                <option value="COMPLETED">Completed</option>
                <option value="CANCELLED">Cancelled</option>
              </select>
            </div>

            <div className="text-slate-500 text-xs">
              Showing <span className="font-semibold text-slate-900">{interventions.length}</span> intervention plans
            </div>
          </div>

          {/* Interventions List */}
          <div className="space-y-4">
            {loading ? (
              <div className="p-8 text-center text-xs text-slate-400">Loading intervention registry...</div>
            ) : interventions.length === 0 ? (
              <div className="bg-white rounded-lg border border-slate-200 p-8 text-center text-xs text-slate-400">
                No interventions found for this status.
              </div>
            ) : (
              interventions.map((inv) => (
                <div key={inv.id} className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-3 mb-4">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="font-bold text-sm text-slate-900">{inv.student_name}</span>
                        <span className="text-xs font-mono text-slate-500">({inv.student_roll})</span>
                        <StatusBadge status={inv.status} />
                      </div>
                      <p className="text-xs text-slate-500 mt-0.5">
                        Plan: <span className="font-semibold text-slate-700">{inv.title}</span> • Category: {inv.intervention_type.replace("_", " ")}
                      </p>
                    </div>

                    <div className="flex items-center gap-3">
                      <span className="text-xs text-slate-500">Target Date: {inv.target_date}</span>
                      {inv.status !== "COMPLETED" && (
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => {
                            setSelectedInv(inv);
                            setAssessmentNotes("Observed marked improvement during regular diagnostic review sessions.");
                          }}
                          className="text-xs py-1 px-2.5 text-blue-700 border-blue-200 hover:bg-blue-50"
                        >
                          Record Outcome
                        </Button>
                      )}
                    </div>
                  </div>

                  <p className="text-xs text-slate-700 leading-relaxed mb-3">{inv.description}</p>
                  {inv.notes && (
                    <p className="text-[11px] text-slate-500 italic bg-slate-50 p-2.5 rounded border border-slate-200 mb-3">
                      Faculty Advisor Note: {inv.notes}
                    </p>
                  )}

                  {/* Outcome Report Block */}
                  {inv.outcome && (
                    <div className="p-3.5 rounded-md bg-emerald-50/70 border border-emerald-200 text-xs">
                      <div className="flex items-center justify-between font-bold text-emerald-900 mb-1">
                        <span>Measured Effectiveness</span>
                        <span>Score Gain: +{inv.outcome.score_improvement} points</span>
                      </div>
                      <p className="text-slate-700">{inv.outcome.faculty_assessment}</p>
                      <div className="mt-2 flex flex-wrap items-center gap-4 text-[11px] text-slate-600">
                        <span>Pre-Score: {inv.outcome.pre_score} → Post-Score: {inv.outcome.post_score}</span>
                        <span>Pre-Att: {inv.outcome.pre_attendance}% → Post-Att: {inv.outcome.post_attendance}%</span>
                        <div className="flex items-center gap-1.5">
                          <span>Risk Shift:</span>
                          <RiskBadge level={inv.outcome.pre_risk} showIcon={false} />
                          <span>→</span>
                          <RiskBadge level={inv.outcome.post_risk} showIcon={false} />
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              ))
            )}
          </div>

          <InstitutionalDisclaimer />
        </main>
      </div>

      {/* Record Outcome Modal */}
      {selectedInv && (
        <Modal
          isOpen={true}
          onClose={() => setSelectedInv(null)}
          title={`Record Outcome: ${selectedInv.student_name}`}
          subtitle={`Plan: ${selectedInv.title}`}
        >
          <form onSubmit={handleRecordOutcome} className="space-y-4 text-xs">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Measured Post-Intervention Score</label>
                <input
                  type="number"
                  min="0"
                  max="100"
                  step="0.5"
                  required
                  value={postScore}
                  onChange={(e) => setPostScore(Number(e.target.value))}
                  className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Measured Post-Intervention Attendance (%)</label>
                <input
                  type="number"
                  min="0"
                  max="100"
                  step="0.5"
                  required
                  value={postAttendance}
                  onChange={(e) => setPostAttendance(Number(e.target.value))}
                  className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400"
                />
              </div>
            </div>

            <div>
              <label className="block font-semibold text-slate-700 mb-1">Assessed Risk Category</label>
              <select
                value={postRisk}
                onChange={(e) => setPostRisk(e.target.value)}
                className="w-full px-3 py-2 border border-slate-300 rounded-md bg-white focus:outline-none focus:ring-2 focus:ring-slate-400"
              >
                <option value="LOW">LOW — Risk Resolved / Student Stable</option>
                <option value="MEDIUM">MEDIUM — Moderate Ongoing Support Needed</option>
                <option value="HIGH">HIGH — Critical Risk Remains</option>
              </select>
            </div>

            <div>
              <label className="block font-semibold text-slate-700 mb-1">Faculty Outcome Assessment</label>
              <textarea
                rows={3}
                required
                value={assessmentNotes}
                onChange={(e) => setAssessmentNotes(e.target.value)}
                placeholder="Detail observations on assignment submission discipline, test improvements, and exam readiness..."
                className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400"
              />
            </div>

            <div className="flex justify-end gap-2 pt-2 border-t border-slate-100">
              <Button type="button" variant="outline" size="sm" onClick={() => setSelectedInv(null)}>
                Cancel
              </Button>
              <Button type="submit" size="sm" isLoading={modalLoading}>
                Submit & Record Outcome
              </Button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  );
}
