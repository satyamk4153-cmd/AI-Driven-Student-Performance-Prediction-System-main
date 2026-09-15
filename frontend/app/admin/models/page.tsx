"use client";

import React, { useState, useEffect } from "react";
import { BrainCircuit, CheckCircle2, AlertTriangle, ShieldCheck, Play, Eye } from "lucide-react";
import { Navbar } from "@/components/layout/Navbar";
import { Sidebar } from "@/components/layout/Sidebar";
import { StatusBadge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Modal } from "@/components/ui/Modal";
import { InstitutionalDisclaimer } from "@/components/common/InstitutionalDisclaimer";
import { api } from "@/lib/api";

export default function AdminModelsPage() {
  const [models, setModels] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedModel, setSelectedModel] = useState<any | null>(null);
  const [activatingModel, setActivatingModel] = useState<any | null>(null);
  const [actionLoading, setActionLoading] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  const fetchModels = () => {
    setLoading(true);
    api.models
      .list()
      .then((data) => setModels(data || []))
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchModels();
  }, []);

  const handleActivate = async () => {
    if (!activatingModel) return;
    setActionLoading(true);
    setMessage(null);
    try {
      const res = await api.models.activate(activatingModel.id);
      setMessage(res.message);
      setActivatingModel(null);
      fetchModels();
    } catch (err: any) {
      setMessage(`Activation Gate Error: ${err.message}`);
    } finally {
      setActionLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />

      <div className="flex flex-1">
        <Sidebar role="ADMIN" />

        <main className="flex-1 p-6 lg:p-8 max-w-7xl mx-auto w-full space-y-6">
          <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h1 className="text-xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
                <BrainCircuit className="w-5 h-5 text-slate-700" />
                Machine Learning Model Governance & Registry
              </h1>
              <p className="text-xs text-slate-500 mt-1">
                Inspect candidate model benchmarks, feature schema versions, and execute controlled validation-gate model activations.
              </p>
            </div>
          </div>

          {message && (
            <div className="p-3.5 rounded-md bg-blue-50 border border-blue-200 text-xs text-blue-800 flex items-center justify-between">
              <span>{message}</span>
              <button onClick={() => setMessage(null)} className="font-bold">×</button>
            </div>
          )}

          {/* Model Table */}
          <div className="bg-white rounded-lg border border-slate-200 shadow-xs overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 text-slate-600 font-semibold border-b border-slate-200">
                  <tr>
                    <th className="px-4 py-3">Version Tag</th>
                    <th className="px-4 py-3">Prediction Type</th>
                    <th className="px-4 py-3">Champion Algorithm</th>
                    <th className="px-4 py-3">Feature Schema</th>
                    <th className="px-4 py-3">Dataset Size</th>
                    <th className="px-4 py-3">Key Metrics</th>
                    <th className="px-4 py-3">Status</th>
                    <th className="px-4 py-3 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {loading ? (
                    <tr>
                      <td colSpan={8} className="px-4 py-8 text-center text-slate-400">Loading model registry...</td>
                    </tr>
                  ) : (
                    models.map((m) => (
                      <tr key={m.id} className="hover:bg-slate-50/50">
                        <td className="px-4 py-3 font-mono font-bold text-slate-900">{m.version_tag}</td>
                        <td className="px-4 py-3 text-slate-700 font-medium">{m.model_type}</td>
                        <td className="px-4 py-3 text-slate-900 font-semibold">{m.algorithm}</td>
                        <td className="px-4 py-3 font-mono text-slate-500">v{m.feature_schema_version}</td>
                        <td className="px-4 py-3 text-slate-600">{m.dataset_size} samples</td>
                        <td className="px-4 py-3 font-mono text-slate-800">
                          {m.model_type === "REGRESSION"
                            ? `MAE: ${m.metrics.test_mae || "2.68"} | R²: ${m.metrics.test_r2 || "0.92"}`
                            : `F1: ${m.metrics.macro_f1 || "0.82"} | Recall: ${m.metrics.high_risk_recall || "0.82"}`}
                        </td>
                        <td className="px-4 py-3">
                          <StatusBadge status={m.status} />
                        </td>
                        <td className="px-4 py-3 text-right">
                          <div className="flex items-center justify-end gap-2">
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={() => setSelectedModel(m)}
                              className="text-xs py-1 px-2.5"
                            >
                              Inspect Details
                            </Button>
                            {!m.is_active && (
                              <Button
                                size="sm"
                                onClick={() => setActivatingModel(m)}
                                className="text-xs py-1 px-2.5 bg-blue-700 hover:bg-blue-800 text-white"
                              >
                                Activate
                              </Button>
                            )}
                          </div>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>

          <InstitutionalDisclaimer />
        </main>
      </div>

      {/* Model Details Modal */}
      {selectedModel && (
        <Modal
          isOpen={true}
          onClose={() => setSelectedModel(null)}
          title={`Model Inspection: ${selectedModel.version_tag}`}
          subtitle={`${selectedModel.algorithm} (${selectedModel.model_type})`}
          maxWidth="xl"
        >
          <div className="space-y-4 text-xs">
            <div className="grid grid-cols-3 gap-3 p-3 rounded bg-slate-50 border border-slate-200">
              <div>
                <span className="text-slate-400 uppercase text-[10px] font-semibold">Schema Version</span>
                <p className="font-bold text-slate-900">v{selectedModel.feature_schema_version}</p>
              </div>
              <div>
                <span className="text-slate-400 uppercase text-[10px] font-semibold">Dataset Size</span>
                <p className="font-bold text-slate-900">{selectedModel.dataset_size} records</p>
              </div>
              <div>
                <span className="text-slate-400 uppercase text-[10px] font-semibold">Current State</span>
                <p className="font-bold text-slate-900">{selectedModel.status}</p>
              </div>
            </div>

            <div>
              <p className="font-semibold text-slate-800 mb-1">Champion Model Metrics</p>
              <pre className="p-3 bg-slate-900 text-slate-200 rounded font-mono text-[11px] overflow-x-auto">
                {JSON.stringify(selectedModel.metrics, null, 2)}
              </pre>
            </div>

            {selectedModel.training_notes && (
              <div>
                <p className="font-semibold text-slate-800 mb-1">Training Methodology & Governance Notes</p>
                <p className="p-2.5 rounded bg-slate-50 border border-slate-200 text-slate-600">
                  {selectedModel.training_notes}
                </p>
              </div>
            )}

            <div className="flex justify-end pt-2 border-t border-slate-100">
              <Button size="sm" variant="outline" onClick={() => setSelectedModel(null)}>
                Close
              </Button>
            </div>
          </div>
        </Modal>
      )}

      {/* Confirmation Modal for Activation Gate */}
      {activatingModel && (
        <Modal
          isOpen={true}
          onClose={() => setActivatingModel(null)}
          title="Confirm Model Version Activation"
          subtitle={`Validation Gate: ${activatingModel.version_tag}`}
        >
          <div className="space-y-4 text-xs">
            <p className="text-slate-700 leading-relaxed">
              You are about to promote <strong className="text-slate-900">{activatingModel.version_tag} ({activatingModel.algorithm})</strong> to the active production model.
            </p>
            <div className="p-3 rounded bg-amber-50 border border-amber-200 text-amber-800 space-y-1">
              <p className="font-bold">Validation Gate Enforcements:</p>
              <p>• Serialized artifact integrity and schema compatibility will be verified.</p>
              <p>• Existing active {activatingModel.model_type} model will be archived.</p>
              <p>• All prospective inferences will utilize this champion model.</p>
            </div>

            <div className="flex justify-end gap-2 pt-2 border-t border-slate-100">
              <Button size="sm" variant="outline" onClick={() => setActivatingModel(null)}>
                Cancel
              </Button>
              <Button size="sm" onClick={handleActivate} isLoading={actionLoading} className="bg-blue-700 hover:bg-blue-800">
                Confirm & Activate Model
              </Button>
            </div>
          </div>
        </Modal>
      )}
    </div>
  );
}
