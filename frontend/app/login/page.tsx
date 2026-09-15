"use client";

import React, { useState, useEffect, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Link from "next/link";
import { GraduationCap, Lock, User as UserIcon, Eye, EyeOff, ShieldAlert, ArrowLeft } from "lucide-react";
import { api, ApiException } from "@/lib/api";
import { setAuthSession } from "@/lib/auth";
import { Button } from "@/components/ui/Button";

function LoginForm() {
  const router = useRouter();
  const searchParams = useSearchParams();

  const [usernameOrEmail, setUsernameOrEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [demoMode, setDemoMode] = useState(false);

  useEffect(() => {
    api.auth.getConfig()
      .then(cfg => setDemoMode(cfg.demo_mode))
      .catch(() => setDemoMode(false));
  }, []);

  // Handle URL pre-fill if ?demo=student / faculty / admin
  useEffect(() => {
    const demo = searchParams.get("demo");
    if (demo === "student") {
      fillCredentials("student@edupredict.edu", "StudentPass123!");
    } else if (demo === "faculty") {
      fillCredentials("faculty@edupredict.edu", "FacultyPass123!");
    } else if (demo === "admin") {
      fillCredentials("admin@edupredict.edu", "AdminPass123!");
    }
  }, [searchParams]);

  const fillCredentials = (u: string, p: string) => {
    setUsernameOrEmail(u);
    setPassword(p);
    setErrorMsg(null);
  };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    setLoading(true);

    try {
      const data = await api.auth.login({
        username_or_email: usernameOrEmail,
        password: password,
      });

      setAuthSession({
        id: data.user_id,
        username: data.username,
        email: data.email,
        role: data.role,
        is_active: true,
        student_id: data.student_id,
        faculty_id: data.faculty_id,
      });

      // Role-aware redirection
      if (data.role === "STUDENT") {
        router.push("/student/dashboard");
      } else if (data.role === "FACULTY") {
        router.push("/faculty/dashboard");
      } else if (data.role === "ADMIN") {
        router.push("/admin/dashboard");
      } else {
        router.push("/");
      }
    } catch (err: any) {
      if (err instanceof ApiException) {
        setErrorMsg(err.message);
      } else {
        setErrorMsg("Authentication failed. Please verify credentials.");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col justify-center py-12 sm:px-6 lg:px-8">
      <div className="sm:mx-auto sm:w-full sm:max-w-md">
        <Link href="/" className="inline-flex items-center gap-2 text-xs font-medium text-slate-500 hover:text-slate-800 mb-6">
          <ArrowLeft className="w-3.5 h-3.5" /> Back to Home
        </Link>

        <div className="flex items-center justify-center gap-3">
          <div className="w-10 h-10 rounded-md bg-slate-900 flex items-center justify-center text-white shadow-sm">
            <GraduationCap className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-slate-900 tracking-tight">EduPredict</h2>
            <p className="text-xs text-slate-500">National Metropolitan University</p>
          </div>
        </div>

        <h3 className="mt-4 text-center text-lg font-semibold text-slate-900">
          Sign In to Academic Analytics Portal
        </h3>
        <p className="text-center text-xs text-slate-500 mt-1">
          Access is restricted to authorized students, faculty, and administrative staff.
        </p>
      </div>

      <div className="mt-6 sm:mx-auto sm:w-full sm:max-w-md">
        <div className="bg-white py-8 px-4 shadow-sm border border-slate-200 sm:rounded-lg sm:px-10">
          {errorMsg && (
            <div className="mb-5 p-3 rounded-md bg-red-50 border border-red-200 flex items-start gap-2.5 text-xs text-red-700">
              <ShieldAlert className="w-4 h-4 text-red-600 shrink-0 mt-0.5" />
              <span>{errorMsg}</span>
            </div>
          )}

          <form className="space-y-4" onSubmit={handleLogin}>
            <div>
              <label className="block text-xs font-semibold text-slate-700">
                Institutional Email or Username
              </label>
              <div className="mt-1 relative rounded-md shadow-xs">
                <input
                  type="text"
                  required
                  value={usernameOrEmail}
                  onChange={(e) => setUsernameOrEmail(e.target.value)}
                  placeholder="name@edupredict.edu"
                  className="w-full text-xs px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400 focus:border-slate-400"
                />
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between">
                <label className="block text-xs font-semibold text-slate-700">
                  Password
                </label>
                <Link href="/forgot-password" className="text-[11px] text-slate-500 hover:text-slate-800">
                  Forgot password?
                </Link>
              </div>
              <div className="mt-1 relative rounded-md shadow-xs">
                <input
                  type={showPassword ? "text" : "password"}
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••••••"
                  className="w-full text-xs px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-400 focus:border-slate-400 pr-10"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute inset-y-0 right-0 pr-3 flex items-center text-slate-400 hover:text-slate-600"
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>

            <Button type="submit" size="md" className="w-full mt-2" isLoading={loading}>
              Sign In
            </Button>
          </form>

          {/* Quick Demo Accounts Selection (Requirement 80) */}
          {demoMode && (
            <div className="mt-6 pt-5 border-t border-slate-200">
              <p className="text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-2.5 text-center">
                Evaluation Demo Accounts
              </p>
              <div className="grid grid-cols-3 gap-2 text-xs">
                <button
                  type="button"
                  onClick={() => fillCredentials("student@edupredict.edu", "StudentPass123!")}
                  className="px-2 py-1.5 rounded border border-slate-200 bg-slate-50 hover:bg-slate-100 text-slate-700 font-medium text-center transition-colors"
                >
                  Student
                </button>
                <button
                  type="button"
                  onClick={() => fillCredentials("faculty@edupredict.edu", "FacultyPass123!")}
                  className="px-2 py-1.5 rounded border border-slate-200 bg-slate-50 hover:bg-slate-100 text-slate-700 font-medium text-center transition-colors"
                >
                  Faculty
                </button>
                <button
                  type="button"
                  onClick={() => fillCredentials("admin@edupredict.edu", "AdminPass123!")}
                  className="px-2 py-1.5 rounded border border-slate-200 bg-slate-50 hover:bg-slate-100 text-slate-700 font-medium text-center transition-colors"
                >
                  Admin
                </button>
              </div>
            </div>
          )}
        </div>

        <div className="mt-6 text-center text-xs text-slate-400">
          EduPredict v1.0 • System Protected by RBAC & Session Security
        </div>
      </div>
    </div>
  );
}

export default function LoginPage() {
  return (
    <Suspense fallback={<div className="min-h-screen bg-slate-950 flex items-center justify-center text-slate-400">Loading access portal...</div>}>
      <LoginForm />
    </Suspense>
  );
}
