"use client";

import React, { useState, useEffect } from "react";
import { Navbar } from "@/components/layout/Navbar";
import { Sidebar } from "@/components/layout/Sidebar";
import { WhatIfSimulator } from "@/components/simulator/WhatIfSimulator";
import { api } from "@/lib/api";
import { StudentDetail } from "@/types";

export default function StandaloneSimulatorPage() {
  const [student, setStudent] = useState<StudentDetail | null>(null);

  useEffect(() => {
    api.students.getMe().then((data) => setStudent(data)).catch(() => {});
  }, []);

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />
      <div className="flex flex-1">
        <Sidebar role="STUDENT" />
        <main className="flex-1 p-6 lg:p-8 max-w-6xl mx-auto w-full space-y-6">
          <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs">
            <h1 className="text-xl font-bold text-slate-900 tracking-tight">
              Interactive Academic Performance Simulator
            </h1>
            <p className="text-xs text-slate-500 mt-1">
              Explore how prospective improvements in attendance, study dedication, and assignment discipline shift your model prediction and academic risk category.
            </p>
          </div>

          <WhatIfSimulator
            initialStudentId={student?.id}
            initialValues={
              student
                ? {
                    attendance_percentage: student.attendance_percentage,
                    study_hours_per_week: student.study_hours_per_week,
                    completed_assignments_ratio: student.completed_assignments_ratio,
                    quiz_average: student.quiz_average,
                    internal_assessment_score: student.internal_assessment_score,
                    recent_test_average: student.recent_test_average,
                  }
                : undefined
            }
          />
        </main>
      </div>
    </div>
  );
}
