"use client";

import React, { useState } from "react";
import Link from "next/link";
import { UploadCloud, FileSpreadsheet, CheckCircle2, AlertTriangle, ArrowRight, Download, RefreshCw } from "lucide-react";
import { Navbar } from "@/components/layout/Navbar";
import { Sidebar } from "@/components/layout/Sidebar";
import { Button } from "@/components/ui/Button";
import { InstitutionalDisclaimer } from "@/components/common/InstitutionalDisclaimer";
import { api } from "@/lib/api";
import { ImportPreviewResponse, ImportResultResponse } from "@/types";

export default function CsvImportWizardPage() {
  const [step, setStep] = useState<1 | 2 | 3>(1);
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<ImportPreviewResponse | null>(null);
  const [result, setResult] = useState<ImportResultResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setErrorMsg(null);
    }
  };

  const handleUploadAndPreview = async () => {
    if (!file) return;
    setLoading(true);
    setErrorMsg(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const data = await api.imports.preview(formData);
      setPreview(data);
      setStep(2);
    } catch (err: any) {
      setErrorMsg(err.message || "Failed to process upload.");
    } finally {
      setLoading(false);
    }
  };

  const handleConfirmImport = async () => {
    if (!preview || !file) return;
    setLoading(true);
    setErrorMsg(null);

    try {
      const data = await api.imports.confirm({
        filename: file.name,
        confirmed_rows: preview.preview_rows,
      });
      setResult(data);
      setStep(3);
    } catch (err: any) {
      setErrorMsg(err.message || "Import transaction failed.");
    } finally {
      setLoading(false);
    }
  };

  const downloadSampleCsv = () => {
    const csvContent =
      "roll_number,first_name,last_name,attendance_percentage,previous_semester_score,previous_gpa,internal_assessment_score,assignment_average,quiz_average,midterm_score,study_hours_per_week,completed_assignments_ratio,recent_test_average,backlog_count,late_submission_ratio,performance_trend,recent_decline\n" +
      "CS-2024-901,Jonathan,Baker,84.5,72.0,7.2,74.0,78.0,70.0,75.0,12.0,0.90,74.0,0,0.10,0.5,2.0\n" +
      "CS-2024-902,Samantha,Reed,62.0,58.0,5.8,52.0,55.0,48.0,50.0,5.0,0.65,48.0,1,0.40,-2.5,-12.0\n";
    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.setAttribute("href", url);
    link.setAttribute("download", "edupredict_sample_import.csv");
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar />

      <div className="flex flex-1">
        <Sidebar role="FACULTY" />

        <main className="flex-1 p-6 lg:p-8 max-w-5xl mx-auto w-full space-y-6">
          <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h1 className="text-xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
                <UploadCloud className="w-5 h-5 text-slate-700" />
                Transaction-Safe CSV Data Ingestion Wizard
              </h1>
              <p className="text-xs text-slate-500 mt-1">
                Upload continuous assessment marks, attendance registers, and semester records with pre-import validation checks.
              </p>
            </div>

            <Button size="sm" variant="outline" onClick={downloadSampleCsv} className="gap-1.5 text-xs">
              <Download className="w-3.5 h-3.5" /> Download Sample CSV
            </Button>
          </div>

          {/* Stepper Navigation */}
          <div className="grid grid-cols-3 gap-2 text-center text-xs font-semibold">
            <div className={`p-3 rounded-md border ${step === 1 ? "bg-slate-900 text-white border-slate-900" : "bg-white text-slate-600 border-slate-200"}`}>
              1. File Upload & Schema Check
            </div>
            <div className={`p-3 rounded-md border ${step === 2 ? "bg-slate-900 text-white border-slate-900" : "bg-white text-slate-600 border-slate-200"}`}>
              2. Validation & Preview
            </div>
            <div className={`p-3 rounded-md border ${step === 3 ? "bg-slate-900 text-white border-slate-900" : "bg-white text-slate-600 border-slate-200"}`}>
              3. Execution & Summary
            </div>
          </div>

          {errorMsg && (
            <div className="p-4 rounded-md bg-red-50 border border-red-200 text-xs text-red-700 flex items-start gap-2">
              <AlertTriangle className="w-4 h-4 text-red-600 shrink-0 mt-0.5" />
              <span>{errorMsg}</span>
            </div>
          )}

          {/* Step 1: Upload */}
          {step === 1 && (
            <div className="bg-white rounded-lg border border-slate-200 p-8 shadow-xs text-center space-y-4">
              <div className="border-2 border-dashed border-slate-300 rounded-lg p-10 max-w-lg mx-auto bg-slate-50/50">
                <FileSpreadsheet className="w-10 h-10 text-slate-400 mx-auto mb-3" />
                <p className="text-sm font-bold text-slate-900">Select Academic CSV File</p>
                <p className="text-xs text-slate-500 mt-1 mb-4">
                  Standard comma-separated format (.csv), max 5MB. Must include roll_number and academic score columns.
                </p>

                <input
                  type="file"
                  accept=".csv"
                  id="csv-upload"
                  onChange={handleFileChange}
                  className="hidden"
                />
                <label htmlFor="csv-upload">
                  <Button type="button" size="sm" variant="outline" className="cursor-pointer" onClick={() => document.getElementById("csv-upload")?.click()}>
                    Browse Local File
                  </Button>
                </label>

                {file && (
                  <p className="mt-3 text-xs font-semibold text-slate-800">
                    Selected: {file.name} ({(file.size / 1024).toFixed(1)} KB)
                  </p>
                )}
              </div>

              <div className="flex justify-end pt-4">
                <Button size="sm" disabled={!file} onClick={handleUploadAndPreview} isLoading={loading} className="gap-1.5">
                  Parse & Validate File <ArrowRight className="w-3.5 h-3.5" />
                </Button>
              </div>
            </div>
          )}

          {/* Step 2: Validation & Preview */}
          {step === 2 && preview && (
            <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-xs space-y-6">
              <div className="flex items-center justify-between border-b border-slate-100 pb-4">
                <div>
                  <h3 className="text-sm font-bold text-slate-900">Pre-Import Validation Report</h3>
                  <p className="text-xs text-slate-500">
                    Detected {preview.total_rows_detected} rows. {preview.valid_rows_count} rows passed validation rules.
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-xs font-semibold px-2 py-1 rounded bg-emerald-50 text-emerald-800 border border-emerald-200">
                    {preview.valid_rows_count} Valid Records
                  </span>
                  {preview.validation_issues.length > 0 && (
                    <span className="text-xs font-semibold px-2 py-1 rounded bg-amber-50 text-amber-800 border border-amber-200">
                      {preview.validation_issues.length} Issues Detected
                    </span>
                  )}
                </div>
              </div>

              {/* Validation Issues Table if any */}
              {preview.validation_issues.length > 0 && (
                <div className="p-4 rounded bg-amber-50/60 border border-amber-200 text-xs">
                  <p className="font-bold text-amber-900 mb-2">Validation Exceptions Identified:</p>
                  <div className="max-h-40 overflow-y-auto space-y-1">
                    {preview.validation_issues.map((iss, i) => (
                      <p key={i} className="text-slate-700">
                        Row {iss.row_number}: Column <span className="font-mono font-semibold">{iss.column_name}</span> - {iss.reason}
                      </p>
                    ))}
                  </div>
                </div>
              )}

              {/* Preview Records */}
              <div>
                <p className="text-xs font-semibold text-slate-700 mb-2">Data Preview (First 5 Rows):</p>
                <div className="overflow-x-auto border border-slate-200 rounded">
                  <table className="w-full text-xs text-left">
                    <thead className="bg-slate-50 text-slate-600 font-semibold">
                      <tr>
                        {Object.keys(preview.preview_rows[0] || {}).map((k) => (
                          <th key={k} className="px-3 py-2 border-b border-slate-200">
                            {k}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {preview.preview_rows.map((row, i) => (
                        <tr key={i} className="hover:bg-slate-50/50">
                          {Object.values(row).map((v: any, j) => (
                            <td key={j} className="px-3 py-2 text-slate-700">
                              {v}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="flex items-center justify-between pt-4 border-t border-slate-100">
                <Button size="sm" variant="outline" onClick={() => setStep(1)}>
                  Back
                </Button>
                <Button size="sm" onClick={handleConfirmImport} isLoading={loading}>
                  Confirm & Commit Import Batch
                </Button>
              </div>
            </div>
          )}

          {/* Step 3: Result Summary */}
          {step === 3 && result && (
            <div className="bg-white rounded-lg border border-slate-200 p-8 shadow-xs text-center space-y-4">
              <CheckCircle2 className="w-12 h-12 text-emerald-600 mx-auto" />
              <h3 className="text-base font-bold text-slate-900">Academic Data Ingestion Complete</h3>
              <p className="text-xs text-slate-600 max-w-md mx-auto">
                File <span className="font-semibold text-slate-800">{result.filename}</span> was successfully imported into the academic records database. Machine learning predictions have been refreshed.
              </p>

              <div className="grid grid-cols-3 gap-4 max-w-md mx-auto my-6 text-xs text-left bg-slate-50 p-4 rounded border border-slate-200">
                <div>
                  <span className="text-slate-400 uppercase text-[10px] font-semibold">Processed</span>
                  <p className="font-bold text-base text-slate-900">{result.rows_processed}</p>
                </div>
                <div>
                  <span className="text-slate-400 uppercase text-[10px] font-semibold">Created</span>
                  <p className="font-bold text-base text-emerald-700">{result.records_created}</p>
                </div>
                <div>
                  <span className="text-slate-400 uppercase text-[10px] font-semibold">Updated</span>
                  <p className="font-bold text-base text-blue-700">{result.records_updated}</p>
                </div>
              </div>

              <div className="flex justify-center gap-3">
                <Button size="sm" variant="outline" onClick={() => { setStep(1); setFile(null); }}>
                  Upload Another CSV
                </Button>
                <Link href="/faculty/at-risk">
                  <Button size="sm">
                    View Updated At-Risk Roster
                  </Button>
                </Link>
              </div>
            </div>
          )}

          <InstitutionalDisclaimer compact />
        </main>
      </div>
    </div>
  );
}
