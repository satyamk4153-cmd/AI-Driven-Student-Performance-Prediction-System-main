import { clearAuthSession } from "./auth";

const rawBase = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const cleanBase = rawBase.endsWith("/") ? rawBase.slice(0, -1) : rawBase;
export const API_BASE_URL = cleanBase.endsWith("/api/v1") ? cleanBase : `${cleanBase}/api/v1`;

export interface ApiError {
  code: string;
  message: string;
  details?: Record<string, any>;
}

export class ApiException extends Error {
  code: string;
  details?: Record<string, any>;

  constructor(error: ApiError) {
    super(error.message);
    this.name = "ApiException";
    this.code = error.code || "UNKNOWN_ERROR";
    this.details = error.details;
  }
}

/**
 * Extract CSRF token from document.cookie (Requirement 18, 79).
 */
export function getCsrfToken(): string | null {
  if (typeof document === "undefined") return null;
  const match = document.cookie.match(/(?:^|;\s*)edupredict_csrf=([^;]*)/);
  return match ? decodeURIComponent(match[1]) : null;
}

export async function apiRequest<T = any>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const method = (options.method || "GET").toUpperCase();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> || {}),
  };

  // Attach CSRF header for state-changing requests
  if (["POST", "PUT", "DELETE", "PATCH"].includes(method)) {
    const csrfToken = getCsrfToken();
    if (csrfToken) {
      headers["X-CSRF-Token"] = csrfToken;
    }
  }

  const url = `${API_BASE_URL}${endpoint.startsWith("/") ? endpoint : `/${endpoint}`}`;

  try {
    const res = await fetch(url, {
      ...options,
      credentials: "include", // Ensure HttpOnly session cookies are transmitted (Requirement 77)
      headers,
    });

    if (res.status === 401) {
      clearAuthSession();
      if (typeof window !== "undefined") {
        const path = window.location.pathname;
        if (!path.includes("/login") && !path.includes("/forgot-password") && !path.includes("/reset-password")) {
          window.location.href = "/login?expired=true";
        }
      }
    }

    const data = await res.json().catch(() => null);

    if (!res.ok) {
      const errPayload: ApiError = data?.error || {
        code: "SERVER_ERROR",
        message: data?.detail || `HTTP error ${res.status}`,
        details: {},
      };
      throw new ApiException(errPayload);
    }

    return data as T;
  } catch (err: any) {
    if (err instanceof ApiException) {
      throw err;
    }
    throw new ApiException({
      code: "NETWORK_ERROR",
      message: err.message || "Failed to communicate with the academic server. Please verify network.",
      details: {},
    });
  }
}

// Typed API Methods
export const api = {
  auth: {
    getConfig: () => apiRequest<{ demo_mode: boolean; app_env: string; app_name: string }>("/auth/config"),
    login: (body: any) => apiRequest("/auth/login", { method: "POST", body: JSON.stringify(body) }),
    me: () => apiRequest("/auth/me"),
    changePassword: (body: any) => apiRequest("/auth/change-password", { method: "POST", body: JSON.stringify(body) }),
    forgotPassword: (email: string) => apiRequest("/auth/forgot-password", { method: "POST", body: JSON.stringify({ email }) }),
    resetPassword: (body: any) => apiRequest("/auth/reset-password", { method: "POST", body: JSON.stringify(body) }),
    setupMfa: () => apiRequest("/auth/mfa/setup", { method: "POST" }),
    verifyMfa: (code: string) => apiRequest("/auth/mfa/verify", { method: "POST", body: JSON.stringify({ code }) }),
    logout: () => apiRequest("/auth/logout", { method: "POST" }),
  },
  students: {
    list: (params: string = "") => apiRequest(`/students?${params}`),
    getMe: () => apiRequest("/students/me"),
    getById: (id: string) => apiRequest(`/students/${id}`),
  },
  faculty: {
    getClasses: () => apiRequest("/faculty/classes"),
    getAtRisk: (params: string = "") => apiRequest(`/faculty/at-risk?${params}`),
  },
  predictions: {
    get: (studentId: string) => apiRequest(`/predictions/${studentId}`),
    refresh: (studentId: string) => apiRequest(`/predictions/refresh/${studentId}`, { method: "POST" }),
    getHistory: (studentId: string) => apiRequest(`/predictions/${studentId}/history`),
  },
  simulator: {
    simulate: (body: any, studentId?: string) =>
      apiRequest(`/simulator/simulate${studentId ? `?student_id=${studentId}` : ""}`, {
        method: "POST",
        body: JSON.stringify(body),
      }),
  },
  interventions: {
    list: (params: string = "") => apiRequest(`/interventions?${params}`),
    create: (body: any) => apiRequest("/interventions", { method: "POST", body: JSON.stringify(body) }),
    update: (id: string, body: any) => apiRequest(`/interventions/${id}`, { method: "PUT", body: JSON.stringify(body) }),
    recordOutcome: (id: string, body: any) => apiRequest(`/interventions/${id}/outcome`, { method: "POST", body: JSON.stringify(body) }),
  },
  analytics: {
    institutional: () => apiRequest("/analytics/institutional"),
    attendanceVsScore: (limit: number = 60) => apiRequest(`/analytics/attendance-vs-score?limit=${limit}`),
    predictionVsActual: () => apiRequest("/analytics/prediction-vs-actual"),
  },
  models: {
    list: () => apiRequest("/models"),
    getById: (id: string) => apiRequest(`/models/${id}`),
    activate: (id: string) => apiRequest(`/models/${id}/activate`, { method: "POST" }),
  },
  audit: {
    list: (params: string = "") => apiRequest(`/audit?${params}`),
    dataQuality: () => apiRequest("/audit/data-quality"),
  },
  notifications: {
    list: () => apiRequest("/notifications"),
    markRead: (id: string) => apiRequest(`/notifications/${id}/read`, { method: "POST" }),
    markAllRead: () => apiRequest("/notifications/read-all", { method: "POST" }),
  },
  imports: {
    preview: async (formData: FormData) => {
      const headers: Record<string, string> = {};
      const csrfToken = getCsrfToken();
      if (csrfToken) {
        headers["X-CSRF-Token"] = csrfToken;
      }
      const res = await fetch(`${API_BASE_URL}/imports/preview`, {
        method: "POST",
        credentials: "include",
        headers,
        body: formData,
      });
      const data = await res.json().catch(() => null);
      if (!res.ok) {
        throw new ApiException(
          data?.error || {
            code: "IMPORT_PREVIEW_FAILED",
            message: data?.detail || `HTTP error ${res.status}`,
          }
        );
      }
      return data;
    },
    confirm: (body: any) =>
      apiRequest("/imports/confirm", {
        method: "POST",
        body: JSON.stringify(body),
      }),
    history: () => apiRequest("/imports/history"),
  },
};
