"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { GraduationCap, Bell, LogOut, User as UserIcon, Shield, Sparkles } from "lucide-react";
import { getStoredUser, clearAuthSession } from "@/lib/auth";
import { api } from "@/lib/api";
import { User } from "@/types";

export function Navbar() {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [notifications, setNotifications] = useState<any[]>([]);
  const [showNotifs, setShowNotifs] = useState(false);

  useEffect(() => {
    const u = getStoredUser();
    setUser(u);

    if (u) {
      api.notifications.list()
        .then(data => setNotifications(data || []))
        .catch(() => {});
    }
  }, []);

  const handleLogout = () => {
    api.auth.logout().finally(() => {
      clearAuthSession();
      router.push("/login");
    });
  };

  const unreadCount = notifications.filter(n => !n.is_read).length;

  return (
    <header className="sticky top-0 z-40 w-full bg-white border-b border-slate-200 shadow-xs">
      <div className="px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        {/* Brand & Institution Info */}
        <div className="flex items-center gap-3">
          <Link href="/" className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-md bg-slate-900 flex items-center justify-center text-white shadow-xs">
              <GraduationCap className="w-5 h-5" />
            </div>
            <div>
              <div className="flex items-center gap-1.5">
                <span className="font-bold text-slate-900 tracking-tight text-base">EduPredict</span>
                <span className="text-[10px] uppercase font-semibold px-1.5 py-0.5 rounded bg-slate-100 text-slate-700 border border-slate-200">
                  Institutional
                </span>
              </div>
              <p className="text-[11px] text-slate-500 font-medium hidden sm:block">
                National Metropolitan University • Academic Intelligence
              </p>
            </div>
          </Link>
        </div>

        {/* User Session & Role Controls */}
        <div className="flex items-center gap-4">
          {user ? (
            <>
              {/* Notification Popover */}
              <div className="relative">
                <button
                  onClick={() => setShowNotifs(!showNotifs)}
                  className="relative p-2 rounded-md text-slate-500 hover:text-slate-800 hover:bg-slate-100 transition-colors"
                  aria-label="Notifications"
                >
                  <Bell className="w-4 h-4" />
                  {unreadCount > 0 && (
                    <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-red-600 ring-2 ring-white" />
                  )}
                </button>

                {showNotifs && (
                  <div className="absolute right-0 mt-2 w-80 bg-white rounded-lg border border-slate-200 shadow-lg p-3 z-50 animate-in fade-in zoom-in-95">
                    <div className="flex items-center justify-between pb-2 border-b border-slate-100">
                      <span className="text-xs font-semibold text-slate-800">Academic Alerts</span>
                      <span className="text-[10px] text-slate-500">{unreadCount} unread</span>
                    </div>
                    <div className="mt-2 max-h-64 overflow-y-auto divide-y divide-slate-100 text-xs">
                      {notifications.length === 0 ? (
                        <p className="py-4 text-center text-slate-400">No recent alerts</p>
                      ) : (
                        notifications.map((n) => (
                          <div key={n.id} className="py-2.5 px-1 hover:bg-slate-50 rounded">
                            <p className="font-medium text-slate-800">{n.title}</p>
                            <p className="mt-0.5 text-slate-500 text-[11px]">{n.message}</p>
                          </div>
                        ))
                      )}
                    </div>
                  </div>
                )}
              </div>

              {/* User Profile Pill */}
              <div className="flex items-center gap-2 pl-3 border-l border-slate-200">
                <div className="w-7 h-7 rounded-full bg-slate-100 border border-slate-200 flex items-center justify-center text-slate-700 font-semibold text-xs">
                  {user.username.charAt(0).toUpperCase()}
                </div>
                <div className="hidden md:block text-left text-xs">
                  <p className="font-medium text-slate-900 leading-tight">{user.username}</p>
                  <span className="text-[10px] font-medium text-slate-500 tracking-wide uppercase">
                    {user.role}
                  </span>
                </div>
              </div>

              {/* Logout Button */}
              <button
                onClick={handleLogout}
                className="p-1.5 rounded-md text-slate-400 hover:text-red-600 hover:bg-red-50 transition-colors"
                title="Sign out"
              >
                <LogOut className="w-4 h-4" />
              </button>
            </>
          ) : (
            <div className="flex items-center gap-2">
              <Link
                href="/login"
                className="text-xs font-medium text-slate-700 hover:text-slate-900 px-3 py-1.5 rounded-md hover:bg-slate-100 transition-colors"
              >
                Sign In
              </Link>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
