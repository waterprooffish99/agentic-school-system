'use client';

import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from 'react';
import { useLocale } from 'next-intl';
import { useRouter } from 'next/navigation';
import { clearSession, loginApi, setSession } from '@/lib/api';

// ── Types ──────────────────────────────────────────────────────────

export type UserRole =
  | 'SuperAdmin'
  | 'Principal'
  | 'Teacher'
  | 'Accountant'
  | 'Parent'
  | 'Student';

export interface AuthUser {
  userId: string;
  tenantId: string;
  role: UserRole;
  email: string;
}

interface AuthContextValue {
  user: AuthUser | null;
  isLoading: boolean;
  login: (
    email: string,
    password: string,
    tenantId: string,
  ) => Promise<void>;
  logout: () => void;
  isAuthenticated: boolean;
}

// ── Context ────────────────────────────────────────────────────────

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth must be used within <AuthProvider>');
  }
  return ctx;
}

// ── Role-based route mapping ───────────────────────────────────────

const ROLE_ROUTES: Record<UserRole, string> = {
  SuperAdmin: '/dashboard/admin',
  Principal: '/dashboard/principal',
  Teacher: '/dashboard/teacher',
  Accountant: '/dashboard/finance',
  Parent: '/dashboard/parent',
  Student: '/dashboard/student',
};

/**
 * Return the dashboard route for a given role.
 */
export function getDashboardRoute(role: UserRole): string {
  return ROLE_ROUTES[role] || '/dashboard';
}

// ── Provider ───────────────────────────────────────────────────────

/**
 * AuthProvider — manages JWT token, tenant_id, and user role.
 *
 * - Restores session from localStorage on mount
 * - Provides login() and logout() functions
 * - Redirects to role-appropriate dashboard on login
 * - Clears session and redirects to /login on logout or 401
 */
export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const router = useRouter();
  const locale = useLocale();

  // Restore session on mount
  useEffect(() => {
    const token = localStorage.getItem('asms_access_token');
    const tenantId = localStorage.getItem('asms_tenant_id');
    const role = localStorage.getItem('asms_role') as UserRole | null;
    const userId = localStorage.getItem('asms_user_id');

    if (token && tenantId && role && userId) {
      setUser({ userId, tenantId, role, email: '' });
    }
    setIsLoading(false);
  }, []);

  const login = useCallback(
    async (email: string, password: string, tenantId: string) => {
      setIsLoading(true);
      try {
        const data = await loginApi(email, password, tenantId);

        setSession({
          access_token: data.access_token,
          refresh_token: data.refresh_token,
          tenant_id: tenantId,
          role: data.role,
          user_id: '', // Will be decoded from JWT in future
        });

        const role = data.role as UserRole;
        setUser({
          userId: '',
          tenantId,
          role,
          email,
        });

        // Redirect to role-appropriate dashboard
        const route = getDashboardRoute(role);
        router.push(`/${locale}${route}`);
      } finally {
        setIsLoading(false);
      }
    },
    [router, locale],
  );

  const logout = useCallback(() => {
    clearSession();
    setUser(null);
    router.push(`/${locale}/login`);
  }, [router, locale]);

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      isLoading,
      login,
      logout,
      isAuthenticated: !!user,
    }),
    [user, isLoading, login, logout],
  );

  if (isLoading) {
    return null; // Or a loading spinner that doesn't conflict with root DOM
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
