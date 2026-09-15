"use client";

import React, { useState } from "react";
import { Settings, Save, CheckCircle2, ShieldAlert } from "lucide-react";
import { Navbar } from "@/components/layout/Navbar";
import { Sidebar } from "@/components/layout/Sidebar";
import { Button } from "@/components/ui/Button";
import { InstitutionalDisclaimer } from "@/components/common/InstitutionalDisclaimer";

export default function AdminSettingsPage() {
  const [institutionName, setInstitutionName] = useState("National Metropolitan University");
  const [academicYear, setAcademicYear] = useState("2026–2027");
  const [minAttendance, setMinAttendance] = useState(75.0);
  const [highRiskThreshold, setHighRiskThreshold] = useState(50.0);
  const [medRiskThreshold, setMedRiskThreshold] = useState(65.0);
  const [saved, setSaved] = useState(false);

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />

      <div className="flex flex-1">
        <Sidebar role="ADMIN" />

        <main className="flex-1 p-6 lg:p-8 max-w-4xl mx-auto w-full space-y-6">
          <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h1 className="text-xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
                <Settings className="w-5 h-5 text-slate-700" />
                Institutional Policy & Model Threshold Settings
              </h1>
              <p className="text-xs text-slate-500 mt-1">
                Configure early warning alert boundaries, attendance eligibility minimums, and institutional parameters.
              </p>
            </div>
          </div>

          {saved && (
            <div className="p-3.5 rounded-md bg-emerald-50 border border-emerald-200 text-xs text-emerald-800 flex items-center gap-2 font-medium">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
              Institutional parameters successfully updated.
            </div>
          )}

          <form onSubmit={handleSave} className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs space-y-6 text-xs">
            <div>
              <h3 className="text-sm font-bold text-slate-900 mb-3 border-b border-slate-100 pb-2">
                1. Institutional Identity
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Institution Name</label>
                  <input
                    type="text"
                    value={institutionName}
                    onChange={(e) => setInstitutionName(e.target.value)}
                    className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Active Academic Term</label>
                  <input
                    type="text"
                    value={academicYear}
                    onChange={(e) => setAcademicYear(e.target.value)}
                    className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400"
                  />
                </div>
              </div>
            </div>

            <div>
              <h3 className="text-sm font-bold text-slate-900 mb-3 border-b border-slate-100 pb-2">
                2. Academic Early Warning Thresholds
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">
                    Minimum Required Attendance (%)
                  </label>
                  <input
                    type="number"
                    min="50"
                    max="90"
                    step="0.5"
                    value={minAttendance}
                    onChange={(e) => setMinAttendance(Number(e.target.value))}
                    className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400"
                  />
                  <span className="text-[10px] text-slate-400">Trigger attendance warning if below</span>
                </div>

                <div>
                  <label className="block font-semibold text-slate-700 mb-1">
                    High Risk Upper Score Limit
                  </label>
                  <input
                    type="number"
                    min="30"
                    max="60"
                    step="1"
                    value={highRiskThreshold}
                    onChange={(e) => setHighRiskThreshold(Number(e.target.value))}
                    className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400"
                  />
                  <span className="text-[10px] text-slate-400">Projected score &lt; {highRiskThreshold} = High Risk</span>
                </div>

                <div>
                  <label className="block font-semibold text-slate-700 mb-1">
                    Moderate Risk Upper Score Limit
                  </label>
                  <input
                    type="number"
                    min="55"
                    max="75"
                    step="1"
                    value={medRiskThreshold}
                    onChange={(e) => setMedRiskThreshold(Number(e.target.value))}
                    className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400"
                  />
                  <span className="text-[10px] text-slate-400">Projected score {highRiskThreshold}–{medRiskThreshold} = Moderate</span>
                </div>
              </div>
            </div>

            <div>
              <h3 className="text-sm font-bold text-slate-900 mb-3 border-b border-slate-100 pb-2">
                3. Letter Grading Scale Benchmark
              </h3>
              <div className="grid grid-cols-6 gap-2 text-center text-xs">
                <div className="p-2.5 rounded bg-slate-50 border border-slate-200">
                  <span className="font-bold text-slate-900 block">A+</span>
                  <span className="text-slate-500 text-[11px]">90 – 100</span>
                </div>
                <div className="p-2.5 rounded bg-slate-50 border border-slate-200">
                  <span className="font-bold text-slate-900 block">A</span>
                  <span className="text-slate-500 text-[11px]">80 – 89.9</span>
                </div>
                <div className="p-2.5 rounded bg-slate-50 border border-slate-200">
                  <span className="font-bold text-slate-900 block">B</span>
                  <span className="text-slate-500 text-[11px]">70 – 79.9</span>
                </div>
                <div className="p-2.5 rounded bg-slate-50 border border-slate-200">
                  <span className="font-bold text-slate-900 block">C</span>
                  <span className="text-slate-500 text-[11px]">60 – 69.9</span>
                </div>
                <div className="p-2.5 rounded bg-slate-50 border border-slate-200">
                  <span className="font-bold text-slate-900 block">D</span>
                  <span className="text-slate-500 text-[11px]">50 – 59.9</span>
                </div>
                <div className="p-2.5 rounded bg-red-50 border border-red-200">
                  <span className="font-bold text-red-700 block">F</span>
                  <span className="text-red-600 text-[11px]">&lt; 50.0</span>
                </div>
              </div>
            </div>

            <div className="flex justify-end pt-4 border-t border-slate-100">
              <Button type="submit" size="md" className="gap-2">
                <Save className="w-4 h-4" /> Save Policy Settings
              </Button>
            </div>
          </form>

          <InstitutionalDisclaimer compact />
        </main>
      </div>
    </div>
  );
}
