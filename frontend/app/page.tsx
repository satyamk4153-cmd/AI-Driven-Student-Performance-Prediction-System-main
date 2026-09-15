"use client";

import React from "react";
import Link from "next/link";
import {
  GraduationCap,
  ShieldCheck,
  TrendingUp,
  AlertTriangle,
  Compass,
  CheckCircle2,
  ArrowRight,
  BrainCircuit,
  FileSpreadsheet,
  Users,
  Lock
} from "lucide-react";
import { Navbar } from "@/components/layout/Navbar";
import { Button } from "@/components/ui/Button";
import { InstitutionalDisclaimer } from "@/components/common/InstitutionalDisclaimer";

export default function LandingPage() {
  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <Navbar />

      {/* Hero Section */}
      <section className="border-b border-slate-200 bg-white py-20 lg:py-24">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 text-center">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-slate-100 border border-slate-200 text-xs font-semibold text-slate-700 mb-6">
            <ShieldCheck className="w-3.5 h-3.5 text-slate-900" />
            Institutional Academic Analytics Platform
          </div>

          <h1 className="text-4xl sm:text-5xl font-extrabold tracking-tight text-slate-900 max-w-3xl mx-auto leading-tight">
            Understand performance before it becomes a problem.
          </h1>

          <p className="mt-5 text-lg text-slate-600 max-w-2xl mx-auto font-normal leading-relaxed">
            An academic analytics platform that helps institutions identify performance risks early, explain the contributing factors with transparency, and support students with timely, evidence-based interventions.
          </p>

          <div className="mt-8 flex flex-col sm:flex-row items-center justify-center gap-3">
            <Link href="/login">
              <Button size="lg" className="w-full sm:w-auto">
                Sign In to University Portal
                <ArrowRight className="w-4 h-4 ml-1.5" />
              </Button>
            </Link>
            <Link href="/login?demo=student">
              <Button size="lg" variant="outline" className="w-full sm:w-auto">
                Explore Demo Environment
              </Button>
            </Link>
          </div>

          <p className="mt-4 text-xs text-slate-400">
            Compliant with FERPA principles • Role-Based Access Control • Assistive AI Governance
          </p>
        </div>
      </section>

      {/* The Academic Journey Workflow (Data -> Outcome) */}
      <section className="py-16 border-b border-slate-200 bg-slate-100/60">
        <div className="max-w-6xl mx-auto px-4 sm:px-6">
          <div className="text-center max-w-xl mx-auto mb-12">
            <h2 className="text-xs font-bold uppercase tracking-widest text-slate-500">
              The Decision-Support Lifecycle
            </h2>
            <p className="text-2xl font-bold text-slate-900 mt-1">
              From Raw Signals to Measurable Outcomes
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-7 gap-3 text-center">
            {[
              { step: "1", title: "DATA", desc: "Continuous attendance, quiz, and assignment logs." },
              { step: "2", title: "INSIGHT", desc: "Trend velocity, recent decline, and submission discipline." },
              { step: "3", title: "PREDICTION", desc: "Estimated score with uncertainty intervals." },
              { step: "4", title: "EXPLANATION", desc: "SHAP attributions and plain-language factors." },
              { step: "5", title: "EARLY WARNING", desc: "Proactive alert thresholds for faculty advisors." },
              { step: "6", title: "INTERVENTION", desc: "Targeted tutoring, mentoring, and recovery plans." },
              { step: "7", title: "OUTCOME", desc: "Longitudinal tracking of score and attendance gain." },
            ].map((item, idx) => (
              <div key={idx} className="bg-white p-4 rounded-lg border border-slate-200 shadow-2xs flex flex-col justify-between">
                <div>
                  <span className="w-6 h-6 rounded-full bg-slate-900 text-white font-bold text-xs inline-flex items-center justify-center mb-2">
                    {item.step}
                  </span>
                  <h3 className="font-bold text-xs tracking-wider text-slate-900">{item.title}</h3>
                </div>
                <p className="text-[11px] text-slate-500 mt-2 leading-snug">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Three Pillars: Students, Faculty, Administrators */}
      <section className="py-16 bg-white border-b border-slate-200">
        <div className="max-w-6xl mx-auto px-4 sm:px-6">
          <div className="text-center max-w-2xl mx-auto mb-14">
            <h2 className="text-xs font-bold uppercase tracking-widest text-slate-500">Tailored Portals</h2>
            <p className="text-3xl font-bold text-slate-900 mt-1">
              Empowering Every Academic Stakeholder
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {/* Students */}
            <div className="p-6 rounded-lg border border-slate-200 bg-slate-50/50 flex flex-col justify-between">
              <div>
                <div className="w-10 h-10 rounded-md bg-blue-50 text-blue-800 flex items-center justify-center mb-4">
                  <GraduationCap className="w-5 h-5" />
                </div>
                <h3 className="text-lg font-bold text-slate-900">For Students</h3>
                <p className="mt-2 text-xs text-slate-600 leading-relaxed">
                  Transparent visibility into academic trajectory without opaque rankings. Understand personal performance trends, explore What-If scenarios, and access targeted study guidance.
                </p>
                <ul className="mt-4 space-y-2 text-xs text-slate-700">
                  <li className="flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                    Personal score projection & confidence interval
                  </li>
                  <li className="flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                    Interactive What-If simulator
                  </li>
                  <li className="flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                    Transparent protective & risk factors
                  </li>
                </ul>
              </div>
              <Link href="/login?demo=student" className="mt-6">
                <Button variant="outline" size="sm" className="w-full">
                  Explore Student View
                </Button>
              </Link>
            </div>

            {/* Faculty */}
            <div className="p-6 rounded-lg border border-slate-200 bg-slate-50/50 flex flex-col justify-between">
              <div>
                <div className="w-10 h-10 rounded-md bg-amber-50 text-amber-800 flex items-center justify-center mb-4">
                  <Users className="w-5 h-5" />
                </div>
                <h3 className="text-lg font-bold text-slate-900">For Faculty & Advisors</h3>
                <p className="mt-2 text-xs text-slate-600 leading-relaxed">
                  Continuous cohort monitoring with early warning indicators. Identify declining trends early, review evidence-based recommendations, and log structured interventions.
                </p>
                <ul className="mt-4 space-y-2 text-xs text-slate-700">
                  <li className="flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                    At-risk student prioritized filtering
                  </li>
                  <li className="flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                    Diagnostic student profile drilldowns
                  </li>
                  <li className="flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                    Intervention creation & outcome tracking
                  </li>
                </ul>
              </div>
              <Link href="/login?demo=faculty" className="mt-6">
                <Button variant="outline" size="sm" className="w-full">
                  Explore Faculty View
                </Button>
              </Link>
            </div>

            {/* Administrators */}
            <div className="p-6 rounded-lg border border-slate-200 bg-slate-50/50 flex flex-col justify-between">
              <div>
                <div className="w-10 h-10 rounded-md bg-slate-100 text-slate-800 flex items-center justify-center mb-4">
                  <ShieldCheck className="w-5 h-5" />
                </div>
                <h3 className="text-lg font-bold text-slate-900">For Deans & Admins</h3>
                <p className="mt-2 text-xs text-slate-600 leading-relaxed">
                  Institutional oversight, model governance, data quality auditing, and verification of student retention outcomes across departments.
                </p>
                <ul className="mt-4 space-y-2 text-xs text-slate-700">
                  <li className="flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                    Model version registry & activation gate
                  </li>
                  <li className="flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                    Data completeness & quality telemetry
                  </li>
                  <li className="flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                    Immutable audit logging & compliance
                  </li>
                </ul>
              </div>
              <Link href="/login?demo=admin" className="mt-6">
                <Button variant="outline" size="sm" className="w-full">
                  Explore Admin View
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Ethical Commitment & Footer */}
      <footer className="mt-auto bg-slate-900 text-white py-12">
        <div className="max-w-6xl mx-auto px-4 sm:px-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8 items-center pb-8 border-b border-slate-800">
            <div>
              <div className="flex items-center gap-2 mb-2">
                <GraduationCap className="w-5 h-5 text-white" />
                <span className="font-bold text-base tracking-tight">EduPredict Platform</span>
              </div>
              <p className="text-xs text-slate-400 max-w-md">
                An assistive intelligence platform developed to uphold academic success, transparent early warning, and supportive faculty-student mentoring partnerships.
              </p>
            </div>
            <div className="text-xs text-slate-400 md:text-right">
              <p className="font-semibold text-slate-200">National Metropolitan University</p>
              <p>Academic Year 2026–2027 • All Rights Reserved</p>
              <p className="text-[11px] text-slate-500 mt-1">FERPA Compliant • Assistive Analytics Only</p>
            </div>
          </div>
          <div className="pt-6 text-center text-xs text-slate-500">
            Predictions are statistical estimates intended to support academic intervention. They are not definitive judgments about a student’s ability, effort, or future performance.
          </div>
        </div>
      </footer>
    </div>
  );
}
