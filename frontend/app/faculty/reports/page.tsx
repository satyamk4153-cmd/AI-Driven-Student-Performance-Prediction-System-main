"use client";

import React, { useState, useEffect } from "react";
import { FileSpreadsheet, Download, Printer, Filter, CheckCircle2 } from "lucide-react";
import { Navbar } from "@/components/layout/Navbar";
import { Sidebar } from "@/components/layout/Sidebar";
import { RiskBadge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { InstitutionalDisclaimer } from "@/components/common/InstitutionalDisclaimer";
import { api } from "@/lib/api";

export default function FacultyReportsPage() {
  const [students, setStudents] = useState<any[]>([]);
  const [reportType, setReportType] = useState<"AT_RISK" | "COHORT">("AT_RISK");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    const filterParam = reportType === "AT_RISK" ? "risk_level=HIGH" : "";
    api.faculty
      .getAtRisk(filterParam)
      .then((res) => setStudents(res.items || []))
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  }, [reportType]);

  const handlePrint = () => {
    window.print();
  };

  const handleExportCsv = () => {
    if (!students || students.length === 0) return;
    const headers = ["Roll Number", "Student Name", "Program", "Predicted Score", "Grade", "Risk Level", "Attendance", "Trajectory Slope", "Primary Concern"];
    const rows = students.map((s) => [
      `"${s.roll_number}"`,
      `"${s.student_name}"`,
      `"${s.program_code}"`,
      s.predicted_score,
      s.predicted_grade,
      s.risk_level,
      `${s.attendance_percentage}%`,
      s.performance_trend,
      `"${s.primary_concerns.join("; ")}"`,
    ]);

    const csvContent = [headers.join(","), ...rows.map((r) => r.join(","))].join("\n");
    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.setAttribute("href", url);
    link.setAttribute("download", `edupredict_${reportType.toLowerCase()}_report.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />

      <div className="flex flex-1">
        <Sidebar role="FACULTY" />

        <main className="flex-1 p-6 lg:p-8 max-w-7xl mx-auto w-full space-y-6">
          <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4 print:hidden">
            <div>
              <h1 className="text-xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
                <FileSpreadsheet className="w-5 h-5 text-slate-700" />
                Institutional Academic Reports & Export
              </h1>
              <p className="text-xs text-slate-500 mt-1">
                Official institutional reports formatted for academic committee reviews, advisement files, and accreditation audits.
              </p>
            </div>

            <div className="flex items-center gap-2">
              <Button size="sm" variant="outline" onClick={handlePrint} className="gap-1.5 text-xs">
                <Printer className="w-3.5 h-3.5" /> Print Report
              </Button>
              <Button size="sm" onClick={handleExportCsv} className="gap-1.5 text-xs">
                <Download className="w-3.5 h-3.5" /> Download CSV
              </Button>
            </div>
          </div>

          {/* Report Configuration */}
          <div className="bg-white rounded-lg border border-slate-200 p-4 shadow-xs flex items-center justify-between text-xs print:hidden">
            <div className="flex items-center gap-3">
              <span className="font-semibold text-slate-600">Select Report Type:</span>
              <div className="flex rounded-md border border-slate-200 overflow-hidden">
                <button
                  onClick={() => setReportType("AT_RISK")}
                  className={`px-3 py-1.5 font-medium transition-colors ${
                    reportType === "AT_RISK" ? "bg-slate-900 text-white" : "bg-white text-slate-700 hover:bg-slate-50"
                  }`}
                >
                  High-Risk Intervention Dossier
                </button>
                <button
                  onClick={() => setReportType("COHORT")}
                  className={`px-3 py-1.5 font-medium transition-colors ${
                    reportType === "COHORT" ? "bg-slate-900 text-white" : "bg-white text-slate-700 hover:bg-slate-50"
                  }`}
                >
                  Full Monitored Cohort Roster
                </button>
              </div>
            </div>

            <span className="text-slate-500">
              Total Records: <strong className="text-slate-900">{students.length}</strong>
            </span>
          </div>

          {/* Printable Report Document */}
          <div className="bg-white rounded-lg border border-slate-200 p-8 shadow-xs space-y-6 print:border-none print:shadow-none print:p-0">
            {/* Institution Header */}
            <div className="border-b border-slate-900 pb-4">
              <div className="flex justify-between items-start">
                <div>
                  <h2 className="text-base font-extrabold uppercase tracking-wider text-slate-900">
                    National Metropolitan University
                  </h2>
                  <p className="text-xs text-slate-600">Office of Academic Affairs & Student Success</p>
                  <p className="text-xs font-semibold text-slate-900 mt-1">
                    {reportType === "AT_RISK"
                      ? "CONFIDENTIAL: Early Warning Academic Risk Report"
                      : "Comprehensive Student Academic Performance Report"}
                  </p>
                </div>
                <div className="text-right text-[11px] text-slate-500">
                  <p>Term: Fall 2026</p>
                  <p>Model Version: reg_gbdt_v1.0</p>
                  <p>Date Generated: {new Date().toLocaleDateString()}</p>
                </div>
              </div>
            </div>

            {/* Table */}
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-100 text-slate-700 font-bold border-b border-slate-300">
                  <tr>
                    <th className="px-3 py-2">Roll Number</th>
                    <th className="px-3 py-2">Student Name</th>
                    <th className="px-3 py-2">Program</th>
                    <th className="px-3 py-2">Attendance</th>
                    <th className="px-3 py-2">Projected Score</th>
                    <th className="px-3 py-2">Risk Category</th>
                    <th className="px-3 py-2">Assessment Trend</th>
                    <th className="px-3 py-2">Primary Risk Factors</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {students.map((st) => (
                    <tr key={st.student_id}>
                      <td className="px-3 py-2 font-mono font-semibold">{st.roll_number}</td>
                      <td className="px-3 py-2 font-medium text-slate-900">{st.student_name}</td>
                      <td className="px-3 py-2 text-slate-600">{st.program_code}</td>
                      <td className="px-3 py-2">{st.attendance_percentage}%</td>
                      <td className="px-3 py-2 font-bold text-slate-900">
                        {st.predicted_score} ({st.predicted_grade})
                      </td>
                      <td className="px-3 py-2">
                        <RiskBadge level={st.risk_level} showIcon={false} />
                      </td>
                      <td className="px-3 py-2">
                        <span className={st.performance_trend < 0 ? "text-red-700 font-bold" : "text-emerald-700 font-medium"}>
                          {st.performance_trend > 0 ? "+" : ""}{st.performance_trend}
                        </span>
                      </td>
                      <td className="px-3 py-2 text-slate-700">{st.primary_concerns.join(", ")}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="pt-6 border-t border-slate-200 text-[11px] text-slate-500 space-y-1">
              <p className="font-semibold text-slate-700">Ethical Decision Support Endorsement:</p>
              <p>
                This report represents assistive statistical estimations based on verified university records. These metrics are intended to direct proactive academic advisement and must not be utilized for automatic punitive administrative actions.
              </p>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}
