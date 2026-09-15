"use client";

import React from "react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Cell
} from "recharts";

interface RiskDistributionChartProps {
  distribution: {
    HIGH: number;
    MEDIUM: number;
    LOW: number;
  };
}

export function RiskDistributionChart({ distribution }: RiskDistributionChartProps) {
  const data = [
    { name: "Low Risk", count: distribution.LOW || 0, color: "#059669" },
    { name: "Moderate Risk", count: distribution.MEDIUM || 0, color: "#d97706" },
    { name: "High Risk", count: distribution.HIGH || 0, color: "#dc2626" },
  ];

  return (
    <div className="w-full h-64">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 10, right: 20, left: -20, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
          <XAxis dataKey="name" tick={{ fontSize: 11, fill: "#64748b" }} axisLine={{ stroke: "#cbd5e1" }} />
          <YAxis tick={{ fontSize: 11, fill: "#64748b" }} axisLine={{ stroke: "#cbd5e1" }} />
          <Tooltip
            content={({ active, payload }) => {
              if (active && payload && payload.length) {
                const item = payload[0].payload;
                return (
                  <div className="bg-slate-900 text-white text-xs rounded p-2 shadow-md">
                    <p className="font-semibold">{item.name}</p>
                    <p className="text-slate-300">Cohort Count: <span className="font-bold text-white">{item.count} students</span></p>
                  </div>
                );
              }
              return null;
            }}
          />
          <Bar dataKey="count" radius={[4, 4, 0, 0]}>
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={entry.color} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
