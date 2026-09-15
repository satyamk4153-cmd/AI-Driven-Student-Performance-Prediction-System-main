"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  Users,
  AlertTriangle,
  TrendingDown,
  Award,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  SlidersHorizontal,
  ChevronRight
} from "lucide-react";
import { Navbar } from "@/components/layout/Navbar";
import { Sidebar } from "@/components/layout/Sidebar";
import { StatCard } from "@/components/ui/StatCard";
import { RiskBadge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { RiskDistributionChart } from "@/components/charts/RiskDistributionChart";
import { AttendanceVsScoreChart } from "@/components/charts/AttendanceVsScoreChart";
import { InstitutionalDisclaimer } from "@/components/common/InstitutionalDisclaimer";
import { api } from "@/lib/api";
import { getStoredUser } from "@/lib/auth";
import { InstitutionalMetrics } from "@/types";

export default function FacultyDashboardPage() {
  const router = useRouter();
  const [metrics, setMetrics] = useState<InstitutionalMetrics | null>(null);
  const [scatterData, setScatterData] = useState<any[]>([]);
  const [atRiskPreview, setAtRiskPreview] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const user = getStoredUser();
    if (!user || user.role === "STUDENT") {
      router.push("/login");
      return;
    }

    Promise.all([
      api.analytics.institutional(),
      api.analytics.attendanceVsScore(50),
      api.faculty.getAtRisk("page=1&page_size=5&risk_level=HIGH"),
    ])
      .then(([m, s, r]) => {
        setMetrics(m);
        setScatterData(s || []);
        setAtRiskPreview(r.items || []);
      })
      .catch((err) => console.error("Failed to load faculty dashboard:", err))
      .finally(() => setLoading(false));
  }, [router]);

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />

      <div className="flex flex-1">
        <Sidebar role="FACULTY" />

        <main className="flex-1 p-6 lg:p-8 max-w-7xl mx-auto w-full space-y-6">
          {/* Header */}
          <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h1 className="text-xl font-bold text-slate-900 tracking-tight">Faculty Academic Analytics & Early Warning</h1>
              <p className="text-xs text-slate-500 mt-1">
                Continuous cohort telemetry, machine learning risk assessment, and active intervention tracking.
              </p>
            </div>

            <div className="flex items-center gap-3">
              <Link href="/faculty/at-risk">
                <Button size="sm" variant="danger" className="gap-1.5">
                  <AlertTriangle className="w-3.5 h-3.5" />
                  View High-Risk Roster ({metrics?.high_risk_count || 0})
                </Button>
              </Link>
              <Link href="/faculty/imports">
                <Button size="sm" variant="outline">
                  Import CSV Marks
                </Button>
              </Link>
            </div>
          </div>

          {/* Stat Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard
              title="Total Monitored Students"
              value={metrics?.total_students || 0}
              subtitle="Enrolled in active semester classes"
              icon={<Users className="w-4 h-4" />}
            />

            <StatCard
              title="High Academic Risk"
              value={metrics?.high_risk_count || 0}
              subtitle="Score <50 or severe downward slope"
              icon={<AlertTriangle className="w-4 h-4 text-red-600" />}
              badge={<RiskBadge level="HIGH" showIcon={false} />}
            />

            <StatCard
              title="Moderate Risk (Warning)"
              value={metrics?.medium_risk_count || 0}
              subtitle="Score 50–65 or attendance shortfalls"
              icon={<AlertTriangle className="w-4 h-4 text-amber-600" />}
              badge={<RiskBadge level="MEDIUM" showIcon={false} />}
            />

            <StatCard
              title="Cohort Average Projection"
              value={metrics?.average_predicted_score ? `${metrics.average_predicted_score}` : "72.4"}
              subtitle="Mean model projection across cohort"
              icon={<TrendingDown className="w-4 h-4 text-blue-600" />}
              badge={
                <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-blue-50 text-blue-800 border border-blue-200">
                  Target: 75.0
                </span>
              }
            />
          </div>

          {/* Charts Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Risk Distribution Chart */}
            <div className="lg:col-span-5 bg-white rounded-lg border border-slate-200 p-5 shadow-xs">
              <div className="mb-4">
                <h3 className="text-sm font-bold text-slate-900">Cohort Risk Level Breakdown</h3>
                <p className="text-xs text-slate-500">Classification of cohort into Low, Moderate, and High Risk groups.</p>
              </div>

              {metrics && (
                <RiskDistributionChart
                  distribution={{
                    LOW: metrics.low_risk_count,
                    MEDIUM: metrics.medium_risk_count,
                    HIGH: metrics.high_risk_count,
                  }}
                />
              )}
            </div>

            {/* Attendance vs Predicted Score Scatter */}
            <div className="lg:col-span-7 bg-white rounded-lg border border-slate-200 p-5 shadow-xs">
              <div className="mb-4 flex items-center justify-between">
                <div>
                  <h3 className="text-sm font-bold text-slate-900">Attendance vs. Predicted Score Correlation</h3>
                  <p className="text-xs text-slate-500">Cross-plot highlighting students falling below the 75% attendance threshold.</p>
                </div>
              </div>

              <AttendanceVsScoreChart data={scatterData} />
            </div>
          </div>

          {/* Priority Students Needing Immediate Attention */}
          <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="text-sm font-bold text-slate-900">Priority Early-Warning Alerts</h3>
                <p className="text-xs text-slate-500">Students exhibiting steep negative assessment slopes or critical attendance drops.</p>
              </div>
              <Link href="/faculty/at-risk" className="text-xs font-semibold text-slate-700 hover:text-slate-900 flex items-center gap-1">
                View Full At-Risk Roster <ChevronRight className="w-3.5 h-3.5" />
              </Link>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 text-slate-500 font-semibold border-b border-slate-200">
                  <tr>
                    <th className="px-4 py-3">Student Name</th>
                    <th className="px-4 py-3">Roll Number</th>
                    <th className="px-4 py-3">Program</th>
                    <th className="px-4 py-3">Projected Score</th>
                    <th className="px-4 py-3">Risk Level</th>
                    <th className="px-4 py-3">Attendance</th>
                    <th className="px-4 py-3">Trajectory</th>
                    <th className="px-4 py-3">Primary Concern</th>
                    <th className="px-4 py-3 text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {atRiskPreview.length === 0 ? (
                    <tr>
                      <td colSpan={9} className="px-4 py-6 text-center text-slate-400">
                        No critical early warning alerts at this time.
                      </td>
                    </tr>
                  ) : (
                    atRiskPreview.map((st) => (
                      <tr key={st.student_id} className="hover:bg-slate-50/50">
                        <td className="px-4 py-3 font-medium text-slate-900">{st.student_name}</td>
                        <td className="px-4 py-3 font-mono text-slate-600">{st.roll_number}</td>
                        <td className="px-4 py-3 text-slate-600">{st.program_code}</td>
                        <td className="px-4 py-3 font-bold text-slate-900">
                          {st.predicted_score} <span className="text-[10px] text-slate-500">({st.predicted_grade})</span>
                        </td>
                        <td className="px-4 py-3">
                          <RiskBadge level={st.risk_level} />
                        </td>
                        <td className="px-4 py-3 text-slate-700">{st.attendance_percentage}%</td>
                        <td className="px-4 py-3">
                          <span
                            className={`font-semibold ${
                              st.performance_trend < 0 ? "text-red-700" : "text-emerald-700"
                            }`}
                          >
                            {st.performance_trend > 0 ? "+" : ""}
                            {st.performance_trend}
                          </span>
                        </td>
                        <td className="px-4 py-3 text-slate-600">{st.primary_concerns.join(", ")}</td>
                        <td className="px-4 py-3 text-right">
                          <Link href={`/faculty/students/${st.student_id}`}>
                            <Button size="sm" variant="outline" className="text-xs">
                              Inspect Profile
                            </Button>
                          </Link>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>

          <InstitutionalDisclaimer />
        </main>
      </div>
    </div>
  );
}
