"use client";

import React from "react";
import {
  ResponsiveContainer,
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
  Cell
} from "recharts";

interface DataPoint {
  student_name: string;
  roll_number: string;
  attendance: number;
  predicted_score: number;
  risk_level: string;
}

export function AttendanceVsScoreChart({ data }: { data: DataPoint[] }) {
  const getRiskColor = (level: string) => {
    if (level === "HIGH") return "#dc2626"; // red
    if (level === "MEDIUM") return "#d97706"; // amber
    return "#059669"; // emerald
  };

  return (
    <div className="w-full h-72">
      <ResponsiveContainer width="100%" height="100%">
        <ScatterChart margin={{ top: 10, right: 20, left: -10, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis
            type="number"
            dataKey="attendance"
            name="Attendance"
            unit="%"
            domain={[40, 100]}
            tick={{ fontSize: 11, fill: "#64748b" }}
            axisLine={{ stroke: "#cbd5e1" }}
          />
          <YAxis
            type="number"
            dataKey="predicted_score"
            name="Predicted Score"
            domain={[20, 100]}
            tick={{ fontSize: 11, fill: "#64748b" }}
            axisLine={{ stroke: "#cbd5e1" }}
          />
          <Tooltip
            content={({ active, payload }) => {
              if (active && payload && payload.length) {
                const pt = payload[0].payload as DataPoint;
                return (
                  <div className="bg-slate-900 text-white text-xs rounded p-2.5 shadow-md">
                    <p className="font-bold">{pt.student_name} ({pt.roll_number})</p>
                    <p className="mt-1 text-slate-300">Attendance: <span className="font-semibold text-white">{pt.attendance}%</span></p>
                    <p className="text-slate-300">Predicted Score: <span className="font-semibold text-white">{pt.predicted_score}</span></p>
                    <p className="text-slate-300">Risk Level: <span className="font-semibold text-white">{pt.risk_level}</span></p>
                  </div>
                );
              }
              return null;
            }}
          />
          {/* Institutional Minimum Attendance Threshold (75%) */}
          <ReferenceLine x={75} stroke="#64748b" strokeDasharray="4 4" label={{ value: "Min Att (75%)", fill: "#64748b", fontSize: 10 }} />
          <ReferenceLine y={50} stroke="#dc2626" strokeDasharray="4 4" label={{ value: "High Risk (<50)", fill: "#dc2626", fontSize: 10 }} />

          <Scatter name="Students" data={data}>
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={getRiskColor(entry.risk_level)} fillOpacity={0.8} />
            ))}
          </Scatter>
        </ScatterChart>
      </ResponsiveContainer>
    </div>
  );
}
