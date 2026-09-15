"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  AlertTriangle,
  Users,
  Sliders,
  CheckSquare,
  UploadCloud,
  FileSpreadsheet,
  BrainCircuit,
  Database,
  ShieldCheck,
  Settings,
  BookOpen
} from "lucide-react";
import { cn } from "@/lib/utils";
import { UserRole } from "@/types";

interface SidebarProps {
  role?: UserRole | string | null;
  className?: string;
}

export function Sidebar({ role = "STUDENT", className }: SidebarProps) {
  const pathname = usePathname();

  const studentLinks = [
    { href: "/student/dashboard", label: "My Performance", icon: LayoutDashboard },
    { href: "/student/simulator", label: "What-If Simulator", icon: Sliders },
    { href: "/student/interventions", label: "Academic Support", icon: CheckSquare },
  ];

  const facultyLinks = [
    { href: "/faculty/dashboard", label: "Class Overview", icon: LayoutDashboard },
    { href: "/faculty/at-risk", label: "At-Risk Students", icon: AlertTriangle },
    { href: "/faculty/students", label: "Student Directory", icon: Users },
    { href: "/faculty/interventions", label: "Intervention Tracker", icon: CheckSquare },
    { href: "/faculty/imports", label: "Import CSV Data", icon: UploadCloud },
    { href: "/faculty/reports", label: "Academic Reports", icon: FileSpreadsheet },
  ];

  const adminLinks = [
    { href: "/admin/dashboard", label: "Institutional Analytics", icon: LayoutDashboard },
    { href: "/admin/models", label: "Model Governance", icon: BrainCircuit },
    { href: "/admin/data-quality", label: "Data Quality Audit", icon: Database },
    { href: "/admin/audit", label: "System Audit Logs", icon: ShieldCheck },
    { href: "/admin/settings", label: "Policy Settings", icon: Settings },
  ];

  let links = studentLinks;
  if (role === "FACULTY") links = facultyLinks;
  if (role === "ADMIN") links = adminLinks;

  return (
    <aside className={cn("w-64 bg-slate-50 border-r border-slate-200 flex flex-col shrink-0 min-h-[calc(100vh-4rem)]", className)}>
      <div className="p-4">
        <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400 px-3">
          {role} Navigation
        </span>
        <nav className="mt-3 space-y-1">
          {links.map((item) => {
            const Icon = item.icon;
            const isActive = pathname === item.href || (item.href !== "/student/dashboard" && item.href !== "/faculty/dashboard" && item.href !== "/admin/dashboard" && pathname.startsWith(item.href));

            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "flex items-center gap-3 px-3 py-2 text-xs font-medium rounded-md transition-colors",
                  isActive
                    ? "bg-slate-900 text-white shadow-xs"
                    : "text-slate-600 hover:text-slate-900 hover:bg-slate-100"
                )}
              >
                <Icon className={cn("w-4 h-4 shrink-0", isActive ? "text-white" : "text-slate-500")} />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>
      </div>

      <div className="mt-auto p-4 border-t border-slate-200/70 text-[11px] text-slate-500">
        <p className="font-semibold text-slate-700">EduPredict Core v1.0</p>
        <p className="text-[10px] text-slate-400">Model Version: reg_gbdt_v1.0</p>
      </div>
    </aside>
  );
}
