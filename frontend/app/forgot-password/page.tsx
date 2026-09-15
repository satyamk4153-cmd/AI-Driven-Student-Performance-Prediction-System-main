"use client";

import React, { useState } from "react";
import Link from "next/link";
import { GraduationCap, ArrowLeft, Mail, CheckCircle2, ShieldAlert, ArrowRight } from "lucide-react";
import { api, ApiException } from "@/lib/api";
import { Button } from "@/components/ui/Button";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [successInfo, setSuccessInfo] = useState<{ message: string; resetToken?: string | null } | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    setLoading(true);

    try {
      const res = await api.auth.forgotPassword(email.trim());
      setSuccessInfo({
        message: res.message || "If this email is registered, instructions have been dispatched.",
        resetToken: (res as any).reset_token || null,
      });
    } catch (err: any) {
      if (err instanceof ApiException) {
        setErrorMsg(err.message);
      } else {
        setErrorMsg("Failed to process password recovery request. Please try again.");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col justify-center py-12 sm:px-6 lg:px-8">
      <div className="sm:mx-auto sm:w-full sm:max-w-md">
        <Link
          href="/login"
          className="inline-flex items-center gap-2 text-xs font-medium text-slate-500 hover:text-slate-800 mb-6"
        >
          <ArrowLeft className="w-3.5 h-3.5" /> Back to Sign In
        </Link>

        <div className="flex items-center justify-center gap-3">
          <div className="w-10 h-10 rounded-md bg-slate-900 flex items-center justify-center text-white shadow-xs">
            <GraduationCap className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-slate-900 tracking-tight">EduPredict</h2>
            <p className="text-xs text-slate-500">National Metropolitan University</p>
          </div>
        </div>

        <h3 className="mt-4 text-center text-lg font-semibold text-slate-900">
          Account Credential Recovery
        </h3>
        <p className="text-center text-xs text-slate-500 mt-1">
          Enter your registered institutional email address to receive password reset instructions.
        </p>
      </div>

      <div className="mt-6 sm:mx-auto sm:w-full sm:max-w-md">
        <div className="bg-white py-8 px-4 shadow-xs border border-slate-200 sm:rounded-lg sm:px-10">
          {errorMsg && (
            <div className="mb-5 p-3 rounded-md bg-red-50 border border-red-200 flex items-start gap-2.5 text-xs text-red-700">
              <ShieldAlert className="w-4 h-4 text-red-600 shrink-0 mt-0.5" />
              <span>{errorMsg}</span>
            </div>
          )}

          {successInfo ? (
            <div className="space-y-4">
              <div className="p-4 rounded-md bg-emerald-50 border border-emerald-200 flex items-start gap-3">
                <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0 mt-0.5" />
                <div>
                  <h4 className="text-xs font-semibold text-emerald-900">Request Dispatched</h4>
                  <p className="text-xs text-emerald-700 mt-1">{successInfo.message}</p>
                </div>
              </div>

              {successInfo.resetToken && (
                <div className="p-3 bg-amber-50 border border-amber-200 rounded-md">
                  <div className="flex items-center justify-between">
                    <span className="text-[11px] font-semibold text-amber-900 uppercase tracking-wider">
                      Demo Mode Token
                    </span>
                    <Link
                      href={`/reset-password?token=${encodeURIComponent(successInfo.resetToken)}`}
                      className="inline-flex items-center gap-1 text-xs font-medium text-amber-900 underline hover:text-amber-800"
                    >
                      Reset Now <ArrowRight className="w-3.5 h-3.5" />
                    </Link>
                  </div>
                  <p className="text-[11px] text-amber-700 font-mono mt-1 break-all select-all">
                    {successInfo.resetToken}
                  </p>
                </div>
              )}

              <Link
                href="/login"
                className="block text-center text-xs font-medium text-slate-700 hover:text-slate-900 pt-2"
              >
                Return to Sign In
              </Link>
            </div>
          ) : (
            <form className="space-y-4" onSubmit={handleSubmit}>
              <div>
                <label className="block text-xs font-semibold text-slate-700">
                  Registered Institutional Email
                </label>
                <div className="mt-1 relative rounded-md shadow-xs">
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-400">
                    <Mail className="w-4 h-4" />
                  </div>
                  <input
                    type="email"
                    required
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="student@edupredict.edu"
                    className="w-full text-xs pl-9 pr-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400 focus:border-slate-400"
                  />
                </div>
              </div>

              <Button type="submit" size="md" className="w-full mt-2" isLoading={loading}>
                Send Recovery Instructions
              </Button>
            </form>
          )}
        </div>

        <div className="mt-6 text-center text-xs text-slate-400">
          EduPredict v1.0 • National Metropolitan University Academic Affairs
        </div>
      </div>
    </div>
  );
}
