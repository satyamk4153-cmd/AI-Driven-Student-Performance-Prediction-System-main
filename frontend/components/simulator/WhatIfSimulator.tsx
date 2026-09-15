"use client";

import React, { useState, useEffect } from "react";
import { Sliders, ArrowRight, Sparkles, TrendingUp, CheckCircle2, AlertTriangle } from "lucide-react";
import { api } from "@/lib/api";
import { WhatIfSimulationResponse } from "@/types";
import { RiskBadge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { InstitutionalDisclaimer } from "@/components/common/InstitutionalDisclaimer";

interface SimulatorProps {
  initialStudentId?: string;
  initialValues?: {
    attendance_percentage?: number;
    study_hours_per_week?: number;
    completed_assignments_ratio?: number;
    quiz_average?: number;
    internal_assessment_score?: number;
    recent_test_average?: number;
  };
}

export function WhatIfSimulator({ initialStudentId, initialValues }: SimulatorProps) {
  const [attendance, setAttendance] = useState<number>(initialValues?.attendance_percentage || 70);
  const [studyHours, setStudyHours] = useState<number>(initialValues?.study_hours_per_week || 8);
  const [assignmentCompletion, setAssignmentCompletion] = useState<number>(
    initialValues?.completed_assignments_ratio ? Math.round(initialValues.completed_assignments_ratio * 100) : 75
  );
  const [quizAvg, setQuizAvg] = useState<number>(initialValues?.quiz_average || 64);
  const [internalScore, setInternalScore] = useState<number>(initialValues?.internal_assessment_score || 65);
  const [recentTestAvg, setRecentTestAvg] = useState<number>(initialValues?.recent_test_average || 62);

  const [simulation, setSimulation] = useState<WhatIfSimulationResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(false);

  useEffect(() => {
    if (initialValues) {
      if (initialValues.attendance_percentage !== undefined) setAttendance(Math.round(initialValues.attendance_percentage));
      if (initialValues.study_hours_per_week !== undefined) setStudyHours(Math.round(initialValues.study_hours_per_week));
      if (initialValues.completed_assignments_ratio !== undefined) setAssignmentCompletion(Math.round(initialValues.completed_assignments_ratio * 100));
      if (initialValues.quiz_average !== undefined) setQuizAvg(Math.round(initialValues.quiz_average));
      if (initialValues.internal_assessment_score !== undefined) setInternalScore(Math.round(initialValues.internal_assessment_score));
      if (initialValues.recent_test_average !== undefined) setRecentTestAvg(Math.round(initialValues.recent_test_average));
    }
  }, [initialValues]);

  const runSimulation = () => {
    setLoading(true);
    api.simulator
      .simulate(
        {
          attendance_percentage: Number(attendance),
          study_hours_per_week: Number(studyHours),
          completed_assignments_ratio: Number(assignmentCompletion) / 100.0,
          quiz_average: Number(quizAvg),
          internal_assessment_score: Number(internalScore),
          recent_test_average: Number(recentTestAvg),
        },
        initialStudentId
      )
      .then((data) => setSimulation(data))
      .catch((err) => console.error("Simulation error:", err))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    runSimulation();
  }, [attendance, studyHours, assignmentCompletion, quizAvg, internalScore, recentTestAvg]);

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs">
        <div className="flex items-center justify-between border-b border-slate-100 pb-4 mb-6">
          <div>
            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <Sliders className="w-4 h-4 text-slate-700" />
              Academic Trajectory What-If Simulator
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Simulate hypothetical adjustments to study habits, attendance, and assessment metrics to explore projected performance.
            </p>
          </div>
          <Button size="sm" variant="outline" onClick={runSimulation} isLoading={loading}>
            Recompute Scenario
          </Button>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          {/* Controls Column */}
          <div className="lg:col-span-6 space-y-5">
            <div>
              <div className="flex justify-between text-xs font-semibold text-slate-700 mb-1.5">
                <span>Class Attendance</span>
                <span className="font-bold text-slate-900">{attendance}%</span>
              </div>
              <input
                type="range"
                min="40"
                max="100"
                step="1"
                value={attendance}
                onChange={(e) => setAttendance(Number(e.target.value))}
                className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-slate-900"
              />
              <span className="text-[10px] text-slate-400">Institutional Benchmark: ≥75%</span>
            </div>

            <div>
              <div className="flex justify-between text-xs font-semibold text-slate-700 mb-1.5">
                <span>Weekly Self-Study Time</span>
                <span className="font-bold text-slate-900">{studyHours} hrs/week</span>
              </div>
              <input
                type="range"
                min="1"
                max="30"
                step="1"
                value={studyHours}
                onChange={(e) => setStudyHours(Number(e.target.value))}
                className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-slate-900"
              />
              <span className="text-[10px] text-slate-400">Recommended full-time load: 12–16 hrs/week</span>
            </div>

            <div>
              <div className="flex justify-between text-xs font-semibold text-slate-700 mb-1.5">
                <span>Assignment Completion Discipline</span>
                <span className="font-bold text-slate-900">{assignmentCompletion}%</span>
              </div>
              <input
                type="range"
                min="30"
                max="100"
                step="5"
                value={assignmentCompletion}
                onChange={(e) => setAssignmentCompletion(Number(e.target.value))}
                className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-slate-900"
              />
            </div>

            <div>
              <div className="flex justify-between text-xs font-semibold text-slate-700 mb-1.5">
                <span>Target Quiz Average</span>
                <span className="font-bold text-slate-900">{quizAvg} / 100</span>
              </div>
              <input
                type="range"
                min="20"
                max="100"
                step="1"
                value={quizAvg}
                onChange={(e) => setQuizAvg(Number(e.target.value))}
                className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-slate-900"
              />
            </div>

            <div>
              <div className="flex justify-between text-xs font-semibold text-slate-700 mb-1.5">
                <span>Target Internal Assessment Score</span>
                <span className="font-bold text-slate-900">{internalScore} / 100</span>
              </div>
              <input
                type="range"
                min="20"
                max="100"
                step="1"
                value={internalScore}
                onChange={(e) => setInternalScore(Number(e.target.value))}
                className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-slate-900"
              />
            </div>

            <div>
              <div className="flex justify-between text-xs font-semibold text-slate-700 mb-1.5">
                <span>Recent Test Performance</span>
                <span className="font-bold text-slate-900">{recentTestAvg} / 100</span>
              </div>
              <input
                type="range"
                min="20"
                max="100"
                step="1"
                value={recentTestAvg}
                onChange={(e) => setRecentTestAvg(Number(e.target.value))}
                className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-slate-900"
              />
            </div>
          </div>

          {/* Real-Time Outcome Comparison Column */}
          <div className="lg:col-span-6 bg-slate-50 rounded-lg border border-slate-200 p-5 flex flex-col justify-between">
            {simulation ? (
              <div className="space-y-5">
                <div>
                  <span className="text-xs font-semibold uppercase text-slate-500 tracking-wider">
                    Model Projection Comparison
                  </span>

                  <div className="mt-3 grid grid-cols-2 gap-4">
                    <div className="bg-white p-4 rounded border border-slate-200">
                      <p className="text-xs text-slate-500 font-medium">Current Baseline</p>
                      <p className="mt-1 text-2xl font-bold text-slate-700">{simulation.baseline_score}</p>
                      <div className="mt-2">
                        <RiskBadge level={simulation.baseline_risk} />
                      </div>
                    </div>

                    <div className="bg-white p-4 rounded border border-blue-200 ring-1 ring-blue-100">
                      <p className="text-xs text-blue-700 font-semibold flex items-center justify-between">
                        <span>Projected Outcome</span>
                        <span className="text-[10px] uppercase font-bold px-1.5 py-0.5 rounded bg-blue-50 text-blue-700">
                          {simulation.projected_grade}
                        </span>
                      </p>
                      <p className="mt-1 text-2xl font-bold text-slate-900 flex items-baseline gap-2">
                        {simulation.projected_score}
                        <span
                          className={`text-xs font-bold ${
                            simulation.score_difference >= 0 ? "text-emerald-700" : "text-red-700"
                          }`}
                        >
                          {simulation.score_difference >= 0 ? `+${simulation.score_difference}` : simulation.score_difference} pts
                        </span>
                      </p>
                      <div className="mt-2">
                        <RiskBadge level={simulation.projected_risk} />
                      </div>
                    </div>
                  </div>

                  <p className="mt-3 text-xs text-slate-500">
                    Statistically Expected Interval:{" "}
                    <span className="font-semibold text-slate-800">
                      {simulation.projected_lower} – {simulation.projected_upper} points
                    </span>
                  </p>
                </div>

                {/* Scenario Factors Breakdown */}
                {simulation.projected_top_positive.length > 0 && (
                  <div className="border-t border-slate-200 pt-4">
                    <p className="text-xs font-semibold text-slate-700 mb-2">
                      Key Protective Factors in this Scenario:
                    </p>
                    <ul className="space-y-1.5 text-xs">
                      {simulation.projected_top_positive.slice(0, 3).map((f, i) => (
                        <li key={i} className="flex items-center justify-between text-slate-600">
                          <span className="flex items-center gap-1.5">
                            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                            {f.display_name} ({f.value})
                          </span>
                          <span className="font-mono text-emerald-700 font-semibold">+{f.impact} pts</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            ) : (
              <div className="py-12 text-center text-slate-400 text-xs">Computing simulation...</div>
            )}

            <div className="mt-6 pt-4 border-t border-slate-200">
              <InstitutionalDisclaimer compact />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
