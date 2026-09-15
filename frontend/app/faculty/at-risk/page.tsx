"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  AlertTriangle,
  Search,
  Filter,
  ArrowUpDown,
  Download,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  PlusCircle
} from "lucide-react";
import { Navbar } from "@/components/layout/Navbar";
import { Sidebar } from "@/components/layout/Sidebar";
import { RiskBadge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Modal } from "@/components/ui/Modal";
import { InstitutionalDisclaimer } from "@/components/common/InstitutionalDisclaimer";
import { api } from "@/lib/api";

export default function AtRiskStudentsPage() {
  const router = useRouter();
  const [students, setStudents] = useState<any[]>([]);
  const [total, setTotal] = useState<number>(0);
  const [page, setPage] = useState<number>(1);
  const [pageSize] = useState<number>(20);
  const [loading, setLoading] = useState<boolean>(true);

  // Filters
  const [search, setSearch] = useState<string>("");
  const [riskFilter, setRiskFilter] = useState<string>("HIGH");
  const [trendFilter, setTrendFilter] = useState<string>("");

  // Intervention Modal State
  const [selectedStudent, setSelectedStudent] = useState<any | null>(null);
  const [invType, setInvType] = useState("SUBJECT_TUTORING");
  const [invTitle, setInvTitle] = useState("");
  const [invDesc, setInvDesc] = useState("");
  const [invTargetDate, setInvTargetDate] = useState("");
  const [invLoading, setInvLoading] = useState(false);
  const [invSuccess, setInvSuccess] = useState(false);

  const fetchAtRisk = () => {
    setLoading(true);
    const params = new URLSearchParams({
      page: page.toString(),
      page_size: pageSize.toString(),
    });
    if (riskFilter) params.append("risk_level", riskFilter);
    if (trendFilter) params.append("trend", trendFilter);

    api.faculty
      .getAtRisk(params.toString())
      .then((res) => {
        setStudents(res.items || []);
        setTotal(res.total || 0);
      })
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchAtRisk();
  }, [page, riskFilter, trendFilter]);

  const handleOpenInterventionModal = (st: any) => {
    setSelectedStudent(st);
    setInvTitle(`Targeted Academic Recovery for ${st.student_name}`);
    setInvDesc(`Address ${st.primary_concerns.join(", ")} identified through continuous assessment trend.`);
    // Default 30 days from now
    const d = new Date();
    d.setDate(d.getDate() + 30);
    setInvTargetDate(d.toISOString().split("T")[0]);
    setInvSuccess(false);
  };

  const handleCreateIntervention = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedStudent) return;
    setInvLoading(true);
    try {
      await api.interventions.create({
        student_id: selectedStudent.student_id,
        intervention_type: invType,
        title: invTitle,
        description: invDesc,
        target_date: invTargetDate,
      });
      setInvSuccess(true);
      setTimeout(() => {
        setSelectedStudent(null);
        fetchAtRisk();
      }, 1200);
    } catch (err) {
      console.error(err);
    } finally {
      setInvLoading(false);
    }
  };

  const totalPages = Math.ceil(total / pageSize) || 1;

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />

      <div className="flex flex-1">
        <Sidebar role="FACULTY" />

        <main className="flex-1 p-6 lg:p-8 max-w-7xl mx-auto w-full space-y-6">
          {/* Header */}
          <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2">
                <AlertTriangle className="w-5 h-5 text-red-600" />
                <h1 className="text-xl font-bold text-slate-900 tracking-tight">At-Risk Student Early Intervention Roster</h1>
              </div>
              <p className="text-xs text-slate-500 mt-1">
                Prioritized roster of students flagged by machine learning models and deterministic trend deterioration rules.
              </p>
            </div>

            <div className="flex items-center gap-2">
              <Link href="/faculty/reports">
                <Button size="sm" variant="outline" className="gap-1.5">
                  <Download className="w-3.5 h-3.5" /> Export At-Risk Report
                </Button>
              </Link>
            </div>
          </div>

          {/* Filter Bar */}
          <div className="bg-white rounded-lg border border-slate-200 p-4 shadow-xs flex flex-wrap items-center justify-between gap-3 text-xs">
            <div className="flex flex-wrap items-center gap-3">
              {/* Risk Level Filter */}
              <div className="flex items-center gap-1.5">
                <span className="font-semibold text-slate-500">Risk Filter:</span>
                <select
                  value={riskFilter}
                  onChange={(e) => {
                    setRiskFilter(e.target.value);
                    setPage(1);
                  }}
                  className="px-2.5 py-1.5 rounded border border-slate-300 bg-white font-medium text-slate-700"
                >
                  <option value="">All Categories</option>
                  <option value="HIGH">High Risk Only</option>
                  <option value="MEDIUM">Moderate Risk Only</option>
                  <option value="LOW">Low Risk</option>
                </select>
              </div>

              {/* Trend Filter */}
              <div className="flex items-center gap-1.5">
                <span className="font-semibold text-slate-500">Assessment Trajectory:</span>
                <select
                  value={trendFilter}
                  onChange={(e) => {
                    setTrendFilter(e.target.value);
                    setPage(1);
                  }}
                  className="px-2.5 py-1.5 rounded border border-slate-300 bg-white font-medium text-slate-700"
                >
                  <option value="">All Trajectories</option>
                  <option value="declining">Steep Downward Slope</option>
                  <option value="improving">Improving Slope</option>
                </select>
              </div>
            </div>

            <div className="text-slate-500 text-xs">
              Showing <span className="font-semibold text-slate-900">{students.length}</span> of{" "}
              <span className="font-semibold text-slate-900">{total}</span> flagged students
            </div>
          </div>

          {/* Data Table */}
          <div className="bg-white rounded-lg border border-slate-200 shadow-xs overflow-hidden">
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
                    <th className="px-4 py-3">Last Test</th>
                    <th className="px-4 py-3">Primary Concerns</th>
                    <th className="px-4 py-3 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {loading ? (
                    <tr>
                      <td colSpan={10} className="px-4 py-8 text-center text-slate-400">
                        Evaluating cohort models...
                      </td>
                    </tr>
                  ) : students.length === 0 ? (
                    <tr>
                      <td colSpan={10} className="px-4 py-8 text-center text-slate-400">
                        No students matching the selected risk filters.
                      </td>
                    </tr>
                  ) : (
                    students.map((st) => (
                      <tr key={st.student_id} className="hover:bg-slate-50/60">
                        <td className="px-4 py-3 font-semibold text-slate-900">{st.student_name}</td>
                        <td className="px-4 py-3 font-mono text-slate-600">{st.roll_number}</td>
                        <td className="px-4 py-3 text-slate-600">{st.program_code}</td>
                        <td className="px-4 py-3 font-bold text-slate-900">
                          {st.predicted_score} <span className="text-[10px] text-slate-500">({st.predicted_grade})</span>
                        </td>
                        <td className="px-4 py-3">
                          <RiskBadge level={st.risk_level} />
                        </td>
                        <td className="px-4 py-3 text-slate-700 font-medium">{st.attendance_percentage}%</td>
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
                        <td className="px-4 py-3 text-slate-600">
                          {st.last_assessment.score} <span className="text-[10px] text-slate-400">({st.last_assessment.title})</span>
                        </td>
                        <td className="px-4 py-3 text-slate-700 font-medium">
                          {st.primary_concerns.join(", ")}
                        </td>
                        <td className="px-4 py-3 text-right">
                          <div className="flex items-center justify-end gap-2">
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={() => handleOpenInterventionModal(st)}
                              className="text-xs py-1 px-2 gap-1 text-blue-700 hover:text-blue-900 border-blue-200 hover:bg-blue-50"
                            >
                              <PlusCircle className="w-3 h-3" /> Intervene
                            </Button>
                            <Link href={`/faculty/students/${st.student_id}`}>
                              <Button size="sm" variant="outline" className="text-xs py-1 px-2.5">
                                Profile
                              </Button>
                            </Link>
                          </div>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>

            {/* Pagination */}
            <div className="p-4 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
              <span>
                Page {page} of {totalPages}
              </span>
              <div className="flex items-center gap-2">
                <Button
                  size="sm"
                  variant="outline"
                  disabled={page <= 1}
                  onClick={() => setPage(page - 1)}
                  className="px-2 py-1"
                >
                  <ChevronLeft className="w-4 h-4" />
                </Button>
                <Button
                  size="sm"
                  variant="outline"
                  disabled={page >= totalPages}
                  onClick={() => setPage(page + 1)}
                  className="px-2 py-1"
                >
                  <ChevronRight className="w-4 h-4" />
                </Button>
              </div>
            </div>
          </div>

          <InstitutionalDisclaimer />
        </main>
      </div>

      {/* Intervention Creation Modal */}
      {selectedStudent && (
        <Modal
          isOpen={true}
          onClose={() => setSelectedStudent(null)}
          title={`Assign Intervention: ${selectedStudent.student_name}`}
          subtitle={`Student ID: ${selectedStudent.roll_number} • Current Risk: ${selectedStudent.risk_level}`}
        >
          {invSuccess ? (
            <div className="py-6 text-center text-xs space-y-2">
              <CheckCircle2 className="w-8 h-8 text-emerald-600 mx-auto" />
              <p className="font-bold text-slate-900 text-sm">Intervention Successfully Assigned</p>
              <p className="text-slate-500">
                Action plan registered in early intervention records. Student will be notified.
              </p>
            </div>
          ) : (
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
                <label className="block font-semibold text-slate-700 mb-1">Action Description & Commitments</label>
                <textarea
                  rows={3}
                  required
                  value={invDesc}
                  onChange={(e) => setInvDesc(e.target.value)}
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

              <div className="flex justify-end gap-2 pt-2 border-t border-slate-100">
                <Button type="button" variant="outline" size="sm" onClick={() => setSelectedStudent(null)}>
                  Cancel
                </Button>
                <Button type="submit" size="sm" isLoading={invLoading}>
                  Confirm & Assign Intervention
                </Button>
              </div>
            </form>
          )}
        </Modal>
      )}
    </div>
  );
}
