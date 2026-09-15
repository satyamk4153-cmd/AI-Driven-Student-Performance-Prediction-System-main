"use client";

import React, { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import {
  TrendingUp,
  AlertTriangle,
  Award,
  BookOpen,
  Calendar,
  CheckCircle2,
  Clock,
  Sparkles,
  RefreshCw,
  Sliders,
  ChevronRight
} from "lucide-react";
import { Navbar } from "@/components/layout/Navbar";
import { Sidebar } from "@/components/layout/Sidebar";
import { StatCard } from "@/components/ui/StatCard";
import { RiskBadge, StatusBadge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { PerformanceTrendChart } from "@/components/charts/PerformanceTrendChart";
import { WhatIfSimulator } from "@/components/simulator/WhatIfSimulator";
import { InstitutionalDisclaimer } from "@/components/common/InstitutionalDisclaimer";
import { api } from "@/lib/api";
import { getStoredUser } from "@/lib/auth";
import { StudentDetail, RecommendationItem } from "@/types";

export default function StudentDashboardPage() {
  const router = useRouter();
  const [student, setStudent] = useState<StudentDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"overview" | "simulator" | "subjects" | "assessments">("overview");

  useEffect(() => {
    const user = getStoredUser();
    if (!user) {
      router.push("/login");
      return;
    }

    api.students
      .getMe()
      .then((data) => setStudent(data))
      .catch((err) => {
        console.error("Failed to load student profile:", err);
      })
      .finally(() => setLoading(false));
  }, [router]);

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 flex flex-col">
        <Navbar />
        <div className="flex flex-1">
          <Sidebar role="STUDENT" />
          <main className="flex-1 p-8 flex items-center justify-center text-slate-500 text-xs">
            Loading student academic profile...
          </main>
        </div>
      </div>
    );
  }

  if (!student) {
    return (
      <div className="min-h-screen bg-slate-50 flex flex-col">
        <Navbar />
        <div className="flex flex-1">
          <Sidebar role="STUDENT" />
          <main className="flex-1 p-8 text-center text-xs text-slate-500">
            Student record not found. Please log in with a valid student account.
          </main>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />

      <div className="flex flex-1">
        <Sidebar role="STUDENT" />

        <main className="flex-1 p-6 lg:p-8 max-w-7xl mx-auto w-full space-y-6">
          {/* Header Banner */}
          <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-xl font-bold text-slate-900 tracking-tight">
                  Welcome, {student.first_name} {student.last_name}
                </h1>
                <span className="text-xs px-2 py-0.5 rounded bg-slate-100 text-slate-700 font-mono">
                  {student.roll_number}
                </span>
              </div>
              <p className="text-xs text-slate-500 mt-1">
                {student.program_name} ({student.program_code}) • Semester {student.current_semester} • {student.department_name}
              </p>
            </div>

            <div className="flex items-center gap-3">
              <div className="text-right hidden sm:block">
                <p className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Current Academic Status</p>
                <div className="mt-1">
                  <RiskBadge level={student.final_risk_level} />
                </div>
              </div>
            </div>
          </div>

          {/* Navigation Tabs */}
          <div className="border-b border-slate-200">
            <nav className="flex space-x-6 text-xs font-semibold">
              {[
                { id: "overview", label: "Academic Overview" },
                { id: "simulator", label: "What-If Simulator" },
                { id: "subjects", label: "Enrolled Courses" },
                { id: "assessments", label: "Continuous Assessments" },
              ].map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id as any)}
                  className={`pb-3 border-b-2 transition-colors ${
                    activeTab === tab.id
                      ? "border-slate-900 text-slate-900"
                      : "border-transparent text-slate-500 hover:text-slate-700 hover:border-slate-300"
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </nav>
          </div>

          {activeTab === "overview" && (
            <div className="space-y-6">
              {/* Stat Cards Grid */}
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                <StatCard
                  title="Predicted Final Score"
                  value={student.predicted_score ? `${student.predicted_score}` : "N/A"}
                  subtitle={
                    student.predicted_score_lower && student.predicted_score_upper
                      ? `Expected Range: ${student.predicted_score_lower} – ${student.predicted_score_upper}`
                      : "Based on continuous assessments"
                  }
                  badge={
                    <span className="text-xs font-bold px-2 py-0.5 rounded bg-blue-50 text-blue-800 border border-blue-200">
                      Grade: {student.predicted_grade || "—"}
                    </span>
                  }
                />

                <StatCard
                  title="Attendance Rate"
                  value={`${student.attendance_percentage.toFixed(1)}%`}
                  subtitle={student.attendance_percentage >= 75 ? "Satisfies institutional policy" : "Below 75% required target"}
                  trend={{
                    value: student.attendance_percentage >= 75 ? "Compliant" : "Warning",
                    isPositive: student.attendance_percentage >= 75,
                  }}
                />

                <StatCard
                  title="Cumulative GPA"
                  value={student.previous_gpa.toFixed(2)}
                  subtitle="Prior Semester Standing"
                />

                <StatCard
                  title="Recent Performance Margin"
                  value={
                    student.recent_decline !== undefined
                      ? `${student.recent_decline > 0 ? "+" : ""}${student.recent_decline} pts`
                      : "Stable"
                  }
                  subtitle="Latest vs baseline tests"
                  trend={{
                    value: student.recent_decline >= 0 ? "Positive Slope" : "Decline Detected",
                    isPositive: student.recent_decline >= 0,
                  }}
                />
              </div>

              {/* Trajectory Chart & SHAP Explainability Grid */}
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
                {/* Performance Trajectory */}
                <div className="lg:col-span-7 bg-white rounded-lg border border-slate-200 p-5 shadow-xs">
                  <div className="flex items-center justify-between mb-4">
                    <div>
                      <h3 className="text-sm font-bold text-slate-900">Performance Trajectory & Final Prediction</h3>
                      <p className="text-xs text-slate-500">Historical continuous tests with statistical final exam projection.</p>
                    </div>
                  </div>

                  <PerformanceTrendChart
                    assessments={student.assessment_history}
                    predictedScore={student.predicted_score}
                    predictedLower={student.predicted_score_lower}
                    predictedUpper={student.predicted_score_upper}
                  />
                </div>

                {/* Explainable AI Factors */}
                <div className="lg:col-span-5 bg-white rounded-lg border border-slate-200 p-5 shadow-xs flex flex-col justify-between">
                  <div>
                    <h3 className="text-sm font-bold text-slate-900">Model Contributing Factors (Explainability)</h3>
                    <p className="text-xs text-slate-500 mb-4">
                      Key academic variables influencing your current statistical projection.
                    </p>

                    {/* Negative Factors */}
                    {student.top_negative_factors.length > 0 && (
                      <div className="mb-4">
                        <p className="text-xs font-semibold text-red-700 uppercase tracking-wider mb-2">
                          Factors Lowering Projection
                        </p>
                        <div className="space-y-2 text-xs">
                          {student.top_negative_factors.map((factor, i) => (
                            <div key={i} className="flex items-center justify-between p-2 rounded bg-red-50/50 border border-red-100">
                              <span className="font-medium text-slate-700">
                                {factor.display_name} ({factor.value})
                              </span>
                              <span className="font-mono text-red-700 font-semibold">{factor.impact} pts</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Positive Factors */}
                    {student.top_positive_factors.length > 0 && (
                      <div>
                        <p className="text-xs font-semibold text-emerald-700 uppercase tracking-wider mb-2">
                          Protective Factors Supporting Score
                        </p>
                        <div className="space-y-2 text-xs">
                          {student.top_positive_factors.map((factor, i) => (
                            <div key={i} className="flex items-center justify-between p-2 rounded bg-emerald-50/50 border border-emerald-100">
                              <span className="font-medium text-slate-700">
                                {factor.display_name} ({factor.value})
                              </span>
                              <span className="font-mono text-emerald-700 font-semibold">+{factor.impact} pts</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Narrative Explanation */}
                    {student.narrative_explanation && (
                      <div className="mt-4 p-3 bg-slate-50 rounded border border-slate-200 text-xs text-slate-600 leading-relaxed">
                        <p className="font-semibold text-slate-800 mb-1">Academic Summary:</p>
                        {student.narrative_explanation}
                      </div>
                    )}
                  </div>
                </div>
              </div>

              {/* Recommendations Section */}
              <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs">
                <h3 className="text-sm font-bold text-slate-900 mb-1">Actionable Academic Recommendations</h3>
                <p className="text-xs text-slate-500 mb-4">
                  Evidence-based suggestions generated from your assessment trends and attendance metrics.
                </p>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {student.top_negative_factors.length === 0 ? (
                    <div className="p-4 rounded border border-emerald-200 bg-emerald-50/30 text-xs text-emerald-800">
                      You are maintaining consistent performance across attendance, assignments, and test assessments. Continue current study schedule!
                    </div>
                  ) : (
                    student.top_negative_factors.slice(0, 4).map((factor, i) => {
                      let title = "Performance Optimization";
                      let desc = "Review lecture notes and schedule consultation during faculty office hours.";
                      if (factor.feature === "attendance_percentage") {
                        title = "Attendance Recovery Plan";
                        desc = "Attendance is currently below the 75% institutional threshold. Prioritize attending upcoming lectures to avoid exam eligibility issues.";
                      } else if (factor.feature === "recent_decline" || factor.feature === "midterm_score") {
                        title = "Targeted Topic Revision";
                        desc = "Recent test scores show a declining slope. Consult faculty for revision on recent modules and participate in departmental peer study groups.";
                      } else if (factor.feature === "completed_assignments_ratio") {
                        title = "Assignment Submission Catch-Up";
                        desc = "Submit outstanding problem sets to rebuild internal assessment standing before final grading.";
                      }

                      return (
                        <div key={i} className="p-4 rounded-lg border border-slate-200 bg-slate-50/40 hover:border-slate-300 transition-colors">
                          <div className="flex items-center justify-between">
                            <span className="text-xs font-bold text-slate-800">{title}</span>
                            <span className="text-[10px] font-semibold uppercase px-2 py-0.5 rounded bg-slate-200 text-slate-700">
                              Priority
                            </span>
                          </div>
                          <p className="mt-2 text-xs text-slate-600 leading-relaxed">{desc}</p>
                        </div>
                      );
                    })
                  )}
                </div>
              </div>

              {/* Institutional Disclaimer */}
              <InstitutionalDisclaimer />
            </div>
          )}

          {activeTab === "simulator" && (
            <WhatIfSimulator
              initialStudentId={student.id}
              initialValues={{
                attendance_percentage: student.attendance_percentage,
                study_hours_per_week: student.study_hours_per_week,
                completed_assignments_ratio: student.completed_assignments_ratio,
                quiz_average: student.quiz_average,
                internal_assessment_score: student.internal_assessment_score,
                recent_test_average: student.recent_test_average,
              }}
            />
          )}

          {activeTab === "subjects" && (
            <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs">
              <h3 className="text-sm font-bold text-slate-900 mb-1">Enrolled Course Performance</h3>
              <p className="text-xs text-slate-500 mb-5">Course-level breakdown of current assessment scores and attendance rates.</p>

              <div className="overflow-x-auto">
                <table className="w-full text-xs text-left">
                  <thead className="bg-slate-50 text-slate-500 font-semibold border-b border-slate-200">
                    <tr>
                      <th className="px-4 py-3">Course Code</th>
                      <th className="px-4 py-3">Course Name</th>
                      <th className="px-4 py-3">Credits</th>
                      <th className="px-4 py-3">Continuous Avg</th>
                      <th className="px-4 py-3">Attendance</th>
                      <th className="px-4 py-3">Course Risk</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {student.subject_performances.map((sub, i) => (
                      <tr key={i} className="hover:bg-slate-50/50">
                        <td className="px-4 py-3 font-mono font-semibold text-slate-800">{sub.course_code}</td>
                        <td className="px-4 py-3 text-slate-800 font-medium">{sub.course_name}</td>
                        <td className="px-4 py-3 text-slate-600">{sub.credits}</td>
                        <td className="px-4 py-3 font-semibold text-slate-900">{sub.average_score}</td>
                        <td className="px-4 py-3 text-slate-700">{sub.attendance_rate}%</td>
                        <td className="px-4 py-3">
                          <RiskBadge level={sub.risk} />
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {activeTab === "assessments" && (
            <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs">
              <h3 className="text-sm font-bold text-slate-900 mb-1">Continuous Assessment Timeline</h3>
              <p className="text-xs text-slate-500 mb-5">Chronological record of quizzes, assignments, midterms, and lab examinations.</p>

              <div className="overflow-x-auto">
                <table className="w-full text-xs text-left">
                  <thead className="bg-slate-50 text-slate-500 font-semibold border-b border-slate-200">
                    <tr>
                      <th className="px-4 py-3">Seq</th>
                      <th className="px-4 py-3">Assessment Title</th>
                      <th className="px-4 py-3">Type</th>
                      <th className="px-4 py-3">Submission Date</th>
                      <th className="px-4 py-3">Max Marks</th>
                      <th className="px-4 py-3">Obtained Score</th>
                      <th className="px-4 py-3">Discipline</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {student.assessment_history.map((a) => (
                      <tr key={a.id} className="hover:bg-slate-50/50">
                        <td className="px-4 py-3 font-mono text-slate-500">{a.sequence_number}</td>
                        <td className="px-4 py-3 font-medium text-slate-900">{a.title}</td>
                        <td className="px-4 py-3 font-mono text-[11px] text-slate-600">{a.assessment_type}</td>
                        <td className="px-4 py-3 text-slate-600">{a.submission_date}</td>
                        <td className="px-4 py-3 text-slate-600">{a.max_score}</td>
                        <td className="px-4 py-3 font-bold text-slate-900">{a.obtained_score}</td>
                        <td className="px-4 py-3">
                          {a.is_late ? (
                            <span className="inline-flex px-2 py-0.5 rounded text-[10px] font-semibold bg-amber-50 text-amber-800 border border-amber-200">
                              Late
                            </span>
                          ) : (
                            <span className="inline-flex px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-50 text-emerald-800 border border-emerald-200">
                              On Time
                            </span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
