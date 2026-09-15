"use client";

import React from "react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ReferenceLine
} from "recharts";
import { AssessmentItem } from "@/types";

interface PerformanceTrendChartProps {
  assessments: AssessmentItem[];
  predictedScore?: number | null;
  predictedLower?: number | null;
  predictedUpper?: number | null;
}

export function PerformanceTrendChart({
  assessments,
  predictedScore,
  predictedLower,
  predictedUpper
}: PerformanceTrendChartProps) {
  // Format sequential chronological assessment points
  const data = assessments.map((a) => ({
    name: a.title.split(":")[0] || a.title,
    fullTitle: a.title,
    actual: a.obtained_score,
    projected: null as number | null,
    type: "actual"
  }));

  // Append prediction point connected to the last actual point
  if (predictedScore !== undefined && predictedScore !== null) {
    if (data.length > 0) {
      // Set the last point's projected value to bridge the line
      data[data.length - 1].projected = data[data.length - 1].actual;
    }
    data.push({
      name: "Final (Predicted)",
      fullTitle: "Estimated Final Examination Score",
      actual: null as any,
      projected: predictedScore,
      type: "predicted"
    });
  }

  return (
    <div className="w-full h-72">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 10, right: 20, left: -10, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
          <XAxis
            dataKey="name"
            tick={{ fontSize: 11, fill: "#64748b" }}
            axisLine={{ stroke: "#cbd5e1" }}
            tickLine={false}
          />
          <YAxis
            domain={[0, 100]}
            tick={{ fontSize: 11, fill: "#64748b" }}
            axisLine={{ stroke: "#cbd5e1" }}
            tickLine={false}
          />
          <Tooltip
            content={({ active, payload }) => {
              if (active && payload && payload.length) {
                const item = payload[0].payload;
                const isPredicted = item.type === "predicted";
                const val = isPredicted ? item.projected : item.actual;
                return (
                  <div className="bg-slate-900 text-white text-xs rounded p-2.5 shadow-md">
                    <p className="font-semibold">{item.fullTitle}</p>
                    <p className="mt-1 text-slate-300">
                      {isPredicted ? "Statistical Projection:" : "Obtained Score:"}{" "}
                      <span className="font-bold text-white">{val} / 100</span>
                    </p>
                    {isPredicted && predictedLower && predictedUpper && (
                      <p className="text-[10px] text-slate-400 mt-0.5">
                        Expected Range: {predictedLower} – {predictedUpper}
                      </p>
                    )}
                  </div>
                );
              }
              return null;
            }}
          />
          <Legend
            verticalAlign="top"
            align="right"
            iconType="circle"
            wrapperStyle={{ fontSize: "11px", paddingBottom: "10px" }}
          />
          {/* Passing grade threshold reference line */}
          <ReferenceLine y={50} stroke="#dc2626" strokeDasharray="4 4" label={{ value: "Passing (50)", fill: "#dc2626", fontSize: 10 }} />
          <ReferenceLine y={75} stroke="#059669" strokeDasharray="4 4" label={{ value: "Target (75)", fill: "#059669", fontSize: 10 }} />
          
          <Line
            type="monotone"
            dataKey="actual"
            name="Actual Assessment Score"
            stroke="#1e293b"
            strokeWidth={2.5}
            dot={{ r: 4, fill: "#1e293b", strokeWidth: 1 }}
            activeDot={{ r: 6 }}
          />
          <Line
            type="monotone"
            dataKey="projected"
            name="Projected Final Score"
            stroke="#2563eb"
            strokeWidth={2}
            strokeDasharray="5 5"
            dot={{ r: 5, fill: "#2563eb", strokeWidth: 1 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
