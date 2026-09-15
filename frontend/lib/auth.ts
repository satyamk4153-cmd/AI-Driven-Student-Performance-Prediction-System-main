import { User } from "@/types";
import { api } from "./api";

const USER_KEY = "edupredict_user_cache";

/**
 * Get cached user profile for fast optimistic UI hydration (Requirement 78).
 * Never stores or reads authentication tokens from client storage.
 */
export function getStoredUser(): User | null {
  if (typeof window === "undefined") return null;
  const userStr = sessionStorage.getItem(USER_KEY) || localStorage.getItem(USER_KEY);
  if (!userStr) return null;
  try {
    return JSON.parse(userStr);
  } catch {
    return null;
  }
}

/**
 * Cache display user profile in session storage after successful login.
 * Note: Session authentication is strictly managed by server-side HttpOnly cookies.
 */
export function setAuthSession(user: User): void {
  if (typeof window === "undefined") return;
  sessionStorage.setItem(USER_KEY, JSON.stringify(user));
  // Clean up any legacy localStorage tokens if present
  localStorage.removeItem("edupredict_token");
  localStorage.removeItem("edupredict_user");
}

/**
 * Clear client-side user cache.
 */
export function clearAuthSession(): void {
  if (typeof window === "undefined") return;
  sessionStorage.removeItem(USER_KEY);
  localStorage.removeItem("edupredict_user_cache");
  localStorage.removeItem("edupredict_token");
  localStorage.removeItem("edupredict_user");
}

/**
 * Authoritatively verify session against backend /auth/me (Requirement 78).
 */
export async function checkAuth(): Promise<User | null> {
  try {
    const user = await api.auth.me();
    if (user && typeof window !== "undefined") {
      sessionStorage.setItem(USER_KEY, JSON.stringify(user));
    }
    return user;
  } catch {
    clearAuthSession();
    return null;
  }
}

export function hasRole(user: User | null, allowed: string[]): boolean {
  if (!user) return false;
  return allowed.includes(user.role);
}
