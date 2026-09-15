"use client";

import React, { useState, useEffect } from "react";
import { ShieldCheck, Search, ChevronLeft, ChevronRight } from "lucide-react";
import { Navbar } from "@/components/layout/Navbar";
import { Sidebar } from "@/components/layout/Sidebar";
import { Button } from "@/components/ui/Button";
import { formatDate } from "@/lib/utils";
import { api } from "@/lib/api";

export default function AdminAuditLogsPage() {
  const [logs, setLogs] = useState<any[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [actionFilter, setActionFilter] = useState("");
  const [loading, setLoading] = useState(true);

  const fetchAuditLogs = () => {
    setLoading(true);
    const params = new URLSearchParams({
      page: page.toString(),
      page_size: "25",
    });
    if (actionFilter) params.append("action", actionFilter);

    api.audit
      .list(params.toString())
      .then((res) => {
        setLogs(res.items || []);
        setTotal(res.total || 0);
      })
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchAuditLogs();
  }, [page, actionFilter]);

  const totalPages = Math.ceil(total / 25) || 1;

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />

      <div className="flex flex-1">
        <Sidebar role="ADMIN" />

        <main className="flex-1 p-6 lg:p-8 max-w-7xl mx-auto w-full space-y-6">
          <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h1 className="text-xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
                <ShieldCheck className="w-5 h-5 text-slate-700" />
                Immutable System Audit Logs
              </h1>
              <p className="text-xs text-slate-500 mt-1">
                Authoritative record of logins, model activations, intervention modifications, and batch data imports.
              </p>
            </div>
          </div>

          {/* Filter Bar */}
          <div className="bg-white rounded-lg border border-slate-200 p-4 shadow-xs flex items-center justify-between text-xs">
            <div className="flex items-center gap-2">
              <span className="font-semibold text-slate-600">Filter by Event Action:</span>
              <select
                value={actionFilter}
                onChange={(e) => {
                  setActionFilter(e.target.value);
                  setPage(1);
                }}
                className="px-2.5 py-1.5 rounded border border-slate-300 bg-white font-medium text-slate-700"
              >
                <option value="">All Institutional Events</option>
                <option value="LOGIN_SUCCESS">Login Success</option>
                <option value="LOGIN_FAILED">Login Failed</option>
                <option value="PREDICTION_REFRESHED">Prediction Refreshed</option>
                <option value="INTERVENTION_CREATED">Intervention Created</option>
                <option value="INTERVENTION_OUTCOME_RECORDED">Outcome Recorded</option>
                <option value="CSV_IMPORTED">CSV Batch Imported</option>
                <option value="MODEL_ACTIVATED">Model Activated</option>
              </select>
            </div>

            <span className="text-slate-500">
              Total Log Entries: <strong className="text-slate-900">{total}</strong>
            </span>
          </div>

          {/* Log Table */}
          <div className="bg-white rounded-lg border border-slate-200 shadow-xs overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 text-slate-600 font-semibold border-b border-slate-200">
                  <tr>
                    <th className="px-4 py-3">Timestamp (UTC)</th>
                    <th className="px-4 py-3">Actor</th>
                    <th className="px-4 py-3">Action Event</th>
                    <th className="px-4 py-3">Resource Target</th>
                    <th className="px-4 py-3">Context Metadata</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {loading ? (
                    <tr>
                      <td colSpan={5} className="px-4 py-8 text-center text-slate-400">Loading audit trail...</td>
                    </tr>
                  ) : logs.length === 0 ? (
                    <tr>
                      <td colSpan={5} className="px-4 py-8 text-center text-slate-400">No audit events found.</td>
                    </tr>
                  ) : (
                    logs.map((log) => (
                      <tr key={log.id} className="hover:bg-slate-50/50">
                        <td className="px-4 py-3 font-mono text-slate-500">{new Date(log.timestamp).toLocaleString()}</td>
                        <td className="px-4 py-3 font-semibold text-slate-900">{log.actor_username || "SYSTEM"}</td>
                        <td className="px-4 py-3">
                          <span className="px-2 py-0.5 rounded font-mono text-[11px] font-bold bg-slate-100 text-slate-800 border border-slate-200">
                            {log.action}
                          </span>
                        </td>
                        <td className="px-4 py-3 text-slate-700">
                          {log.resource} {log.resource_id ? `(${log.resource_id.slice(0, 8)}...)` : ""}
                        </td>
                        <td className="px-4 py-3 font-mono text-[11px] text-slate-600">
                          {log.metadata ? JSON.stringify(log.metadata) : "—"}
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>

            <div className="p-4 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
              <span>Page {page} of {totalPages}</span>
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
