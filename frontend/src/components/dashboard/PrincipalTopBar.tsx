'use client';

import { clsx } from 'clsx';
import { Bell, Globe, LogOut } from 'lucide-react';
import { useParams, usePathname, useRouter } from 'next/navigation';
import { useCallback, useState } from 'react';
import { useAuth } from '@/providers/AuthProvider';

// ── PrincipalTopBar ────────────────────────────────────────────────────

/**
 * PrincipalTopBar — top status header.
 *
 * Features:
 * - Principal's name and avatar
 * - Notification bell with badge
 * - Language toggle (EN ↔ UR)
 * - Logout button
 */
export function PrincipalTopBar() {
  const { user, logout } = useAuth();
  const router = useRouter();
  const pathname = usePathname();
  const params = useParams();
  const locale = (params?.locale as string) || 'en';

  const [notifOpen, setNotifOpen] = useState(false);

  const toggleLocale = useCallback(() => {
    const newLocale = locale === 'en' ? 'ur' : 'en';
    const pathWithoutLocale = pathname?.replace(/^\/[a-z]{2}/, '') || '/dashboard/principal';
    router.push(`/${newLocale}${pathWithoutLocale}`);
  }, [locale, pathname, router]);

  const handleLogout = useCallback(() => {
    logout();
  }, [logout]);

  const initials = user?.email
    ? user.email
        .split('@')[0]
        .split('.')
        .map((s) => s[0]?.toUpperCase())
        .join('')
        .slice(0, 2)
    : 'PR';

  return (
    <header className="sticky top-0 z-30 bg-white/80 backdrop-blur-md border-b border-slate-200 px-6 py-3">
      <div className="flex items-center justify-between">
        {/* Left: greeting */}
        <div>
          <h2 className="text-lg font-semibold text-slate-800">
            {locale === 'ur' ? 'خوش آمدید' : 'Welcome back'} 👋
          </h2>
          <p className="text-sm text-slate-500">
            {user?.email || 'principal@alphatest.edu'}
          </p>
        </div>

        {/* Right: actions */}
        <div className="flex items-center gap-3">
          {/* Language Toggle */}
          <button
            onClick={toggleLocale}
            className="flex items-center gap-1.5 px-3 py-2 rounded-xl border border-slate-200 text-sm text-slate-600 hover:bg-slate-50 hover:border-slate-300 transition-all"
            aria-label="Switch language"
          >
            <Globe className="w-4 h-4" />
            <span className="font-medium">{locale === 'en' ? 'UR' : 'EN'}</span>
          </button>

          {/* Notifications */}
          <div className="relative">
            <button
              onClick={() => setNotifOpen((p) => !p)}
              className="relative flex items-center justify-center w-10 h-10 rounded-xl border border-slate-200 text-slate-500 hover:bg-slate-50 hover:border-slate-300 transition-all"
              aria-label="Notifications"
            >
              <Bell className="w-5 h-5" />
              <span className="absolute -top-1 -right-1 flex items-center justify-center w-5 h-5 rounded-full bg-rose-500 text-white text-[10px] font-bold">
                3
              </span>
            </button>

            {notifOpen && (
              <>
                <div
                  className="fixed inset-0 z-40"
                  onClick={() => setNotifOpen(false)}
                />
                <div className="absolute right-0 top-12 z-50 w-72 bg-white rounded-2xl border border-slate-200 shadow-xl overflow-hidden">
                  <div className="px-4 py-3 bg-gradient-to-r from-violet-50 to-amber-50 border-b border-slate-100">
                    <p className="font-semibold text-slate-700 text-sm">
                      {locale === 'ur' ? 'اطلاعات' : 'Notifications'}
                    </p>
                  </div>
                  <div className="max-h-64 overflow-y-auto">
                    {[
                      {
                        title: locale === 'ur' ? 'نئی فیس منظوریاں' : 'New fee approvals',
                        time: '5m ago',
                        color: 'bg-amber-400',
                      },
                      {
                        title: locale === 'ur' ? 'حاضری کی رپورٹ' : 'Attendance report ready',
                        time: '1h ago',
                        color: 'bg-emerald-400',
                      },
                      {
                        title: locale === 'ur' ? 'سسٹم اپ ڈیٹ' : 'System update available',
                        time: '3h ago',
                        color: 'bg-sky-400',
                      },
                    ].map((n, i) => (
                      <div
                        key={i}
                        className="flex items-start gap-3 px-4 py-3 border-b border-slate-50 hover:bg-slate-50 transition-colors cursor-pointer"
                      >
                        <span className={clsx('w-2 h-2 rounded-full mt-1.5 shrink-0', n.color)} />
                        <div className="flex-1 min-w-0">
                          <p className="text-sm text-slate-700 truncate">{n.title}</p>
                          <p className="text-xs text-slate-400 mt-0.5">{n.time}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </>
            )}
          </div>

          {/* User Avatar + Logout */}
          <div className="flex items-center gap-2 pl-3 border-l border-slate-200">
            <div className="flex items-center justify-center w-9 h-9 rounded-xl bg-gradient-to-br from-violet-500 to-purple-600 text-white font-semibold text-sm">
              {initials}
            </div>
            <button
              onClick={handleLogout}
              className="flex items-center gap-1.5 px-3 py-2 rounded-xl text-sm text-slate-500 hover:text-rose-600 hover:bg-rose-50 transition-all"
              aria-label="Logout"
            >
              <LogOut className="w-4 h-4" />
              <span className="hidden sm:inline">{locale === 'ur' ? 'لاگ آؤٹ' : 'Logout'}</span>
            </button>
          </div>
        </div>
      </div>
    </header>
  );
}
