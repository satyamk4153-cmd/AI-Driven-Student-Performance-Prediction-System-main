"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import {
  ArrowLeft,
  RefreshCw,
  PlusCircle,
  CheckCircle2,
  Calendar,
  AlertTriangle,
  Clock,
  TrendingDown,
  FileSpreadsheet,
  Award
} from "lucide-react";
import { Navbar } from "@/components/layout/Navbar";
import { Sidebar } from "@/components/layout/Sidebar";
import { StatCard } from "@/components/ui/StatCard";
import { RiskBadge, StatusBadge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Modal } from "@/components/ui/Modal";
import { PerformanceTrendChart } from "@/components/charts/PerformanceTrendChart";
import { InstitutionalDisclaimer } from "@/components/common/InstitutionalDisclaimer";
import { api } from "@/lib/api";
import { StudentDetail, Intervention } from "@/types";

export default function FacultyStudentDetailPage() {
  const params = useParams();
  const router = useRouter();
  const studentId = params.id as string;

  const [student, setStudent] = useState<StudentDetail | null>(null);
  const [interventions, setInterventions] = useState<Intervention[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  // Create Intervention Modal State
  const [isInvModalOpen, setIsInvModalOpen] = useState(false);
  const [invType, setInvType] = useState("SUBJECT_TUTORING");
  const [invTitle, setInvTitle] = useState("");
  const [invDesc, setInvDesc] = useState("");
  const [invTargetDate, setInvTargetDate] = useState("");
  const [invNotes, setInvNotes] = useState("");
  const [invLoading, setInvLoading] = useState(false);

  // Record Outcome Modal State
  const [selectedOutcomeInv, setSelectedOutcomeInv] = useState<Intervention | null>(null);
  const [postScore, setPostScore] = useState<number>(65);
  const [postAttendance, setPostAttendance] = useState<number>(80);
  const [postRisk, setPostRisk] = useState<string>("MEDIUM");
  const [facultyAssessment, setFacultyAssessment] = useState("");
  const [outcomeNotes, setOutcomeNotes] = useState("");
  const [outcomeLoading, setOutcomeLoading] = useState(false);

  const loadProfile = () => {
    setLoading(true);
    Promise.all([
      api.students.getById(studentId),
      api.interventions.list(`student_id=${studentId}`)
    ])
      .then(([st, invs]) => {
        setStudent(st);
        setInterventions(invs.items || []);
      })
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadProfile();
  }, [studentId]);

  const handleRefreshPrediction = async () => {
    setRefreshing(true);
    setMessage(null);
    try {
      const res = await api.predictions.refresh(studentId);
      setMessage(res.message);
      loadProfile();
    } catch (err: any) {
      setMessage("Failed to refresh prediction.");
    } finally {
      setRefreshing(false);
    }
  };

  const handleCreateIntervention = async (e: React.FormEvent) => {
    e.preventDefault();
    setInvLoading(true);
    try {
      await api.interventions.create({
        student_id: studentId,
        intervention_type: invType,
        title: invTitle,
        description: invDesc,
        target_date: invTargetDate ? invTargetDate : undefined,
        notes: invNotes,
      });
      setIsInvModalOpen(false);
      loadProfile();
    } catch (err) {
      console.error(err);
    } finally {
      setInvLoading(false);
    }
  };

  const handleRecordOutcome = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedOutcomeInv) return;
    setOutcomeLoading(true);
    try {
      await api.interventions.recordOutcome(selectedOutcomeInv.id, {
        post_score: Number(postScore),
        post_attendance: Number(postAttendance),
        post_risk: postRisk,
        faculty_assessment: facultyAssessment,
        outcome_notes: outcomeNotes,
      });
      setSelectedOutcomeInv(null);
      loadProfile();
    } catch (err) {
      console.error(err);
    } finally {
      setOutcomeLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 flex flex-col">
        <Navbar />
        <div className="flex flex-1">
          <Sidebar role="FACULTY" />
          <main className="flex-1 p-8 text-center text-xs text-slate-500">Loading student dossier...</main>
        </div>
      </div>
    );
  }

  if (!student) {
    return (
      <div className="min-h-screen bg-slate-50 flex flex-col">
        <Navbar />
        <div className="flex flex-1">
          <Sidebar role="FACULTY" />
          <main className="flex-1 p-8 text-center text-xs text-slate-500">Student not found.</main>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />

      <div className="flex flex-1">
        <Sidebar role="FACULTY" />

        <main className="flex-1 p-6 lg:p-8 max-w-7xl mx-auto w-full space-y-6">
          <div className="flex items-center justify-between">
            <Link href="/faculty/at-risk" className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600 hover:text-slate-900">
              <ArrowLeft className="w-3.5 h-3.5" /> Back to At-Risk Roster
            </Link>

            <div className="flex items-center gap-2">
              <Button
                size="sm"
                variant="outline"
                onClick={handleRefreshPrediction}
                isLoading={refreshing}
                className="gap-1.5"
              >
                <RefreshCw className="w-3.5 h-3.5" /> Recompute ML Prediction
              </Button>
              <Button
                size="sm"
                onClick={() => {
                  setInvTitle(`Academic Support for ${student.first_name}`);
                  const d = new Date();
                  d.setDate(d.getDate() + 30);
                  setInvTargetDate(d.toISOString().split("T")[0]);
                  setIsInvModalOpen(true);
                }}
                className="gap-1.5"
              >
                <PlusCircle className="w-3.5 h-3.5" /> Assign Intervention
              </Button>
            </div>
          </div>

          {message && (
            <div className="p-3 rounded-md bg-blue-50 border border-blue-200 text-xs text-blue-800 flex items-center justify-between">
              <span>{message}</span>
              <button onClick={() => setMessage(null)} className="font-bold">×</button>
            </div>
          )}

          {/* Student Dossier Header */}
          <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2.5">
                <h1 className="text-xl font-bold text-slate-900 tracking-tight">
                  {student.first_name} {student.last_name}
                </h1>
                <span className="text-xs px-2.5 py-0.5 rounded bg-slate-100 text-slate-800 font-mono font-semibold">
                  {student.roll_number}
                </span>
                <RiskBadge level={student.final_risk_level} />
              </div>
              <p className="text-xs text-slate-500 mt-1">
                {student.program_name} ({student.program_code}) • Semester {student.current_semester} • Admission Year: {student.admission_year}
              </p>
            </div>

            <div className="text-right text-xs text-slate-500">
              <p>Email: <span className="font-medium text-slate-700">{student.email}</span></p>
              <p className="mt-0.5">Department: <span className="font-medium text-slate-700">{student.department_name}</span></p>
            </div>
          </div>

          {/* Stat Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard
              title="Predicted Final Score"
              value={student.predicted_score ? `${student.predicted_score}` : "N/A"}
              subtitle={
                student.predicted_score_lower && student.predicted_score_upper
                  ? `Expected Range: ${student.predicted_score_lower} – ${student.predicted_score_upper}`
                  : "Based on active features"
              }
              badge={
                <span className="text-xs font-bold px-2 py-0.5 rounded bg-blue-50 text-blue-800 border border-blue-200">
                  Grade: {student.predicted_grade || "—"}
                </span>
              }
            />

            <StatCard
              title="Current Attendance Rate"
              value={`${student.attendance_percentage.toFixed(1)}%`}
              subtitle={student.attendance_percentage >= 75 ? "Compliant (≥75%)" : "Non-compliant (<75%)"}
              trend={{
                value: student.attendance_percentage >= 75 ? "Satisfactory" : "Critical Deficit",
                isPositive: student.attendance_percentage >= 75,
              }}
            />

            <StatCard
              title="Prior Semester GPA"
              value={student.previous_gpa.toFixed(2)}
              subtitle="Baseline academic aptitude"
            />

            <StatCard
              title="Assessment Slope (Trend)"
              value={`${student.performance_trend > 0 ? "+" : ""}${student.performance_trend}`}
              subtitle={student.performance_trend < 0 ? "Downward trajectory" : "Upward trajectory"}
              trend={{
                value: student.performance_trend >= 0 ? "Improving" : "Declining",
                isPositive: student.performance_trend >= 0,
              }}
            />
          </div>

          {/* Performance Trajectory and Explainability */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            <div className="lg:col-span-7 bg-white rounded-lg border border-slate-200 p-5 shadow-xs">
              <div className="mb-4">
                <h3 className="text-sm font-bold text-slate-900">Assessment Trajectory & Projected Exam Score</h3>
                <p className="text-xs text-slate-500">Sequential tests plotted against final statistical model projection.</p>
              </div>

              <PerformanceTrendChart
                assessments={student.assessment_history}
                predictedScore={student.predicted_score}
                predictedLower={student.predicted_score_lower}
                predictedUpper={student.predicted_score_upper}
              />
            </div>

            <div className="lg:col-span-5 bg-white rounded-lg border border-slate-200 p-5 shadow-xs flex flex-col justify-between">
              <div>
                <h3 className="text-sm font-bold text-slate-900">SHAP Factor Attribution Analysis</h3>
                <p className="text-xs text-slate-500 mb-4">
                  Quantitative feature impact weights derived from tree model inference.
                </p>

                {student.top_negative_factors.length > 0 && (
                  <div className="mb-4">
                    <p className="text-xs font-semibold text-red-700 uppercase tracking-wider mb-2">
                      Primary Factors Driving Academic Risk:
                    </p>
                    <div className="space-y-2 text-xs">
                      {student.top_negative_factors.map((f, i) => (
                        <div key={i} className="flex items-center justify-between p-2 rounded bg-red-50/60 border border-red-100">
                          <span className="font-medium text-slate-800">
                            {f.display_name} ({f.value})
                          </span>
                          <span className="font-mono text-red-700 font-bold">{f.impact} pts</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {student.top_positive_factors.length > 0 && (
                  <div>
                    <p className="text-xs font-semibold text-emerald-700 uppercase tracking-wider mb-2">
                      Protective Positive Contributors:
                    </p>
                    <div className="space-y-2 text-xs">
                      {student.top_positive_factors.map((f, i) => (
                        <div key={i} className="flex items-center justify-between p-2 rounded bg-emerald-50/60 border border-emerald-100">
                          <span className="font-medium text-slate-800">
                            {f.display_name} ({f.value})
                          </span>
                          <span className="font-mono text-emerald-700 font-bold">+{f.impact} pts</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              {student.narrative_explanation && (
                <div className="mt-4 p-3 bg-slate-50 rounded border border-slate-200 text-xs text-slate-600">
                  <p className="font-semibold text-slate-800 mb-1">Algorithmic Advisory Summary:</p>
                  {student.narrative_explanation}
                </div>
              )}
            </div>
          </div>

          {/* Interventions & Outcomes Management */}
          <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="text-sm font-bold text-slate-900">Intervention History & Outcome Evaluation</h3>
                <p className="text-xs text-slate-500">Record of assigned recovery protocols and measured post-intervention outcomes.</p>
              </div>
              <Button size="sm" onClick={() => setIsInvModalOpen(true)} className="text-xs gap-1.5">
                <PlusCircle className="w-3.5 h-3.5" /> New Plan
              </Button>
            </div>

            {interventions.length === 0 ? (
              <div className="py-8 text-center text-xs text-slate-400 border border-dashed border-slate-200 rounded-md">
                No active or past interventions recorded for this student.
              </div>
            ) : (
              <div className="space-y-4">
                {interventions.map((inv) => (
                  <div key={inv.id} className="p-4 rounded-lg border border-slate-200 bg-slate-50/30">
                    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-200 pb-2 mb-3">
                      <div>
                        <div className="flex items-center gap-2">
                          <span className="font-bold text-xs text-slate-900">{inv.title}</span>
                          <StatusBadge status={inv.status} />
                        </div>
                        <p className="text-[11px] text-slate-500 mt-0.5">
                          Assigned: {inv.assigned_faculty_name} • Type: {inv.intervention_type.replace("_", " ")}
                        </p>
                      </div>

                      <div className="flex items-center gap-3">
                        <span className="text-xs text-slate-500">Target: {inv.target_date}</span>
                        {inv.status !== "COMPLETED" && (
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => {
                              setSelectedOutcomeInv(inv);
                              setPostScore(student.internal_assessment_score + 8);
                              setPostAttendance(student.attendance_percentage + 10);
                              setFacultyAssessment("Observed marked improvement during remedial review sessions.");
                            }}
                            className="text-xs py-1 px-2.5 text-blue-700 border-blue-200 hover:bg-blue-50"
                          >
                            Record Outcome
                          </Button>
                        )}
                      </div>
                    </div>

                    <p className="text-xs text-slate-600 mb-2">{inv.description}</p>
                    {inv.notes && (
                      <p className="text-[11px] text-slate-500 italic bg-white p-2 rounded border border-slate-200">
                        Faculty Private Note: {inv.notes}
                      </p>
                    )}

                    {/* Outcome Evaluation */}
                    {inv.outcome && (
                      <div className="mt-3 p-3 rounded bg-emerald-50/70 border border-emerald-200 text-xs">
                        <div className="flex items-center justify-between font-bold text-emerald-900 mb-1">
                          <span>Measured Outcome Assessment</span>
                          <span>Score Gain: +{inv.outcome.score_improvement} pts</span>
                        </div>
                        <p className="text-slate-700">{inv.outcome.faculty_assessment}</p>
                        <div className="mt-2 flex items-center gap-4 text-[11px] text-slate-600">
                          <span>Post Score: {inv.outcome.post_score}</span>
                          <span>Post Attendance: {inv.outcome.post_attendance}%</span>
                          <div className="flex items-center gap-1">
                            <span>Post Risk:</span>
                            <RiskBadge level={inv.outcome.post_risk} showIcon={false} />
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>

          <InstitutionalDisclaimer />
        </main>
      </div>

      {/* Create Intervention Modal */}
      <Modal
        isOpen={isInvModalOpen}
        onClose={() => setIsInvModalOpen(false)}
        title={`Assign Intervention: ${student.first_name} ${student.last_name}`}
        subtitle={`Roll Number: ${student.roll_number}`}
      >
        <form onSubmit={handleCreateIntervention} className="space-y-4 text-xs">
          <div>
            <label className="block font-semibold text-slate-700 mb-1">Intervention Category</label>
            <select
              value={invType}
              onChange={(e) => setInvType(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 rounded-md bg-white focus:outline-none focus:ring-2 focus:ring-slate-400"
            >
              <option value="SUBJECT_TUTORING">Subject Tutoring & Remedial Review</option>
              <option value="ATTENDANCE_FOLLOWUP">Attendance Advisory Consultation</option>
              <option value="ACADEMIC_COUNSELLING">Academic Counselling</option>
              <option value="MENTORING">Faculty Mentorship Partnership</option>
              <option value="ASSIGNMENT_SUPPORT">Assignment Catch-Up & Study Hall</option>
              <option value="STUDY_PLANNING">Time Management & Study Scheduling</option>
            </select>
          </div>

          <div>
            <label className="block font-semibold text-slate-700 mb-1">Plan Title</label>
            <input
              type="text"
              required
              value={invTitle}
              onChange={(e) => setInvTitle(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400"
            />
          </div>

          <div>
            <label className="block font-semibold text-slate-700 mb-1">Action Description & Agreed Commitments</label>
            <textarea
              rows={3}
              required
              value={invDesc}
              onChange={(e) => setInvDesc(e.target.value)}
              placeholder="Outline meeting frequency, review modules, and milestones..."
              className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400"
            />
          </div>

          <div>
            <label className="block font-semibold text-slate-700 mb-1">Target Evaluation Date</label>
            <input
              type="date"
              required
              value={invTargetDate}
              onChange={(e) => setInvTargetDate(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400"
            />
          </div>

          <div>
            <label className="block font-semibold text-slate-700 mb-1">Private Faculty Notes (Protected)</label>
            <textarea
              rows={2}
              value={invNotes}
              onChange={(e) => setInvNotes(e.target.value)}
              placeholder="Confidential advisor observations not visible to student..."
              className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400"
            />
          </div>

          <div className="flex justify-end gap-2 pt-2 border-t border-slate-100">
            <Button type="button" variant="outline" size="sm" onClick={() => setIsInvModalOpen(false)}>
              Cancel
            </Button>
            <Button type="submit" size="sm" isLoading={invLoading}>
              Confirm & Assign Plan
            </Button>
          </div>
        </form>
      </Modal>

      {/* Record Outcome Modal */}
      {selectedOutcomeInv && (
        <Modal
          isOpen={true}
          onClose={() => setSelectedOutcomeInv(null)}
          title="Record Post-Intervention Outcome"
          subtitle={`Plan: ${selectedOutcomeInv.title}`}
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
              <label className="block font-semibold text-slate-700 mb-1">Post-Intervention Risk Assessment</label>
              <select
                value={postRisk}
                onChange={(e) => setPostRisk(e.target.value)}
                className="w-full px-3 py-2 border border-slate-300 rounded-md bg-white focus:outline-none focus:ring-2 focus:ring-slate-400"
              >
                <option value="LOW">LOW — Risk Resolved / Stable</option>
                <option value="MEDIUM">MEDIUM — Moderate Ongoing Support Needed</option>
                <option value="HIGH">HIGH — Critical Risk Remains</option>
              </select>
            </div>

            <div>
              <label className="block font-semibold text-slate-700 mb-1">Faculty Outcome Assessment</label>
              <textarea
                rows={3}
                required
                value={facultyAssessment}
                onChange={(e) => setFacultyAssessment(e.target.value)}
                placeholder="Describe academic progress, attendance recovery, and response to tutoring..."
                className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400"
              />
            </div>

            <div>
              <label className="block font-semibold text-slate-700 mb-1">Internal Notes</label>
              <textarea
                rows={2}
                value={outcomeNotes}
                onChange={(e) => setOutcomeNotes(e.target.value)}
                placeholder="Additional administrative context..."
                className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400"
              />
            </div>

            <div className="flex justify-end gap-2 pt-2 border-t border-slate-100">
              <Button type="button" variant="outline" size="sm" onClick={() => setSelectedOutcomeInv(null)}>
                Cancel
              </Button>
              <Button type="submit" size="sm" isLoading={outcomeLoading}>
                Submit Outcome Assessment
              </Button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  );
}
