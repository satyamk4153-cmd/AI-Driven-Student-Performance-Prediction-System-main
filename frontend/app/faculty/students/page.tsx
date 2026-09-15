"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { Search, ChevronLeft, ChevronRight, Users, Eye } from "lucide-react";
import { Navbar } from "@/components/layout/Navbar";
import { Sidebar } from "@/components/layout/Sidebar";
import { RiskBadge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { api } from "@/lib/api";
import { StudentSummary } from "@/types";

export default function StudentDirectoryPage() {
  const [students, setStudents] = useState<StudentSummary[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [riskFilter, setRiskFilter] = useState("");
  const [loading, setLoading] = useState(true);

  const fetchStudents = () => {
    setLoading(true);
    const params = new URLSearchParams({
      page: page.toString(),
      page_size: "20",
    });
    if (search) params.append("search", search);
    if (riskFilter) params.append("risk_level", riskFilter);

    api.students
      .list(params.toString())
      .then((res) => {
        setStudents(res.items || []);
        setTotal(res.total || 0);
      })
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchStudents();
  }, [page, riskFilter]);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(1);
    fetchStudents();
  };

  const totalPages = Math.ceil(total / 20) || 1;

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />
      <div className="flex flex-1">
        <Sidebar role="FACULTY" />
        <main className="flex-1 p-6 lg:p-8 max-w-7xl mx-auto w-full space-y-6">
          <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h1 className="text-xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
                <Users className="w-5 h-5 text-slate-700" />
                Institutional Student Directory
              </h1>
              <p className="text-xs text-slate-500 mt-1">
                Directory of all active enrolled students with continuous assessment summaries and risk levels.
              </p>
            </div>
          </div>

          <div className="bg-white rounded-lg border border-slate-200 p-4 shadow-xs flex flex-wrap items-center justify-between gap-3 text-xs">
            <form onSubmit={handleSearchSubmit} className="flex items-center gap-2 flex-1 max-w-md">
              <div className="relative w-full">
                <input
                  type="text"
                  placeholder="Search by student name or roll number..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  className="w-full pl-8 pr-3 py-1.5 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400"
                />
                <Search className="w-4 h-4 text-slate-400 absolute left-2.5 top-2" />
              </div>
              <Button type="submit" size="sm" variant="secondary">
                Search
              </Button>
            </form>

            <div className="flex items-center gap-2">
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
                <option value="LOW">Low Risk Only</option>
              </select>
            </div>
          </div>

          <div className="bg-white rounded-lg border border-slate-200 shadow-xs overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 text-slate-500 font-semibold border-b border-slate-200">
                  <tr>
                    <th className="px-4 py-3">Roll Number</th>
                    <th className="px-4 py-3">Student Name</th>
                    <th className="px-4 py-3">Degree Program</th>
                    <th className="px-4 py-3">Semester</th>
                    <th className="px-4 py-3">Attendance</th>
                    <th className="px-4 py-3">Predicted Score</th>
                    <th className="px-4 py-3">Risk Level</th>
                    <th className="px-4 py-3">Trajectory</th>
                    <th className="px-4 py-3 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {loading ? (
                    <tr>
                      <td colSpan={9} className="px-4 py-8 text-center text-slate-400">Loading directory...</td>
                    </tr>
                  ) : students.length === 0 ? (
                    <tr>
                      <td colSpan={9} className="px-4 py-8 text-center text-slate-400">No student records found.</td>
                    </tr>
                  ) : (
                    students.map((st) => (
                      <tr key={st.id} className="hover:bg-slate-50/50">
                        <td className="px-4 py-3 font-mono font-semibold text-slate-800">{st.roll_number}</td>
                        <td className="px-4 py-3 font-medium text-slate-900">{st.full_name}</td>
                        <td className="px-4 py-3 text-slate-600">{st.program_code}</td>
                        <td className="px-4 py-3 text-slate-600">{st.current_semester}</td>
                        <td className="px-4 py-3 text-slate-700">{st.attendance_percentage ? `${st.attendance_percentage}%` : "—"}</td>
                        <td className="px-4 py-3 font-bold text-slate-900">
                          {st.predicted_score ?? "—"} <span className="text-[10px] text-slate-500">({st.predicted_grade || "—"})</span>
                        </td>
                        <td className="px-4 py-3">
                          <RiskBadge level={st.risk_level} />
                        </td>
                        <td className="px-4 py-3">
                          <span className={`font-semibold ${(st.performance_trend || 0) < 0 ? "text-red-700" : "text-emerald-700"}`}>
                            {(st.performance_trend || 0) > 0 ? "+" : ""}{st.performance_trend ?? "0.0"}
                          </span>
                        </td>
                        <td className="px-4 py-3 text-right">
                          <Link href={`/faculty/students/${st.id}`}>
                            <Button size="sm" variant="outline" className="text-xs py-1 px-2.5 gap-1">
                              <Eye className="w-3 h-3" /> View Dossier
                            </Button>
                          </Link>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>

            <div className="p-4 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
              <span>Page {page} of {totalPages} ({total} students total)</span>
              <div className="flex items-center gap-2">
                <Button size="sm" variant="outline" disabled={page <= 1} onClick={() => setPage(page - 1)} className="px-2 py-1">
                  <ChevronLeft className="w-4 h-4" />
                </Button>
                <Button size="sm" variant="outline" disabled={page >= totalPages} onClick={() => setPage(page + 1)} className="px-2 py-1">
                  <ChevronRight className="w-4 h-4" />
                </Button>
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}
