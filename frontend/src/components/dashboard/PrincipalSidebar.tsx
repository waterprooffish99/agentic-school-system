'use client';

import { clsx } from 'clsx';
import {
  LayoutDashboard,
  ClipboardCheck,
  DollarSign,
  Users,
  Settings,
  GraduationCap,
  ChevronLeft,
} from 'lucide-react';
import Link from 'next/link';
import { useParams, usePathname } from 'next/navigation';
import { useCallback, useState } from 'react';

// ── Nav Items ──────────────────────────────────────────────────────────

interface NavItem {
  label: string;
  labelUr?: string;
  href: string;
  icon: typeof LayoutDashboard;
}

const NAV_ITEMS: NavItem[] = [
  {
    label: 'Dashboard',
    labelUr: 'ڈیش بورڈ',
    href: '/dashboard/principal',
    icon: LayoutDashboard,
  },
  {
    label: 'Attendance',
    labelUr: 'حاضری',
    href: '/dashboard/attendance',
    icon: ClipboardCheck,
  },
  {
    label: 'Finance',
    labelUr: 'مالیات',
    href: '/dashboard/finance',
    icon: DollarSign,
  },
  {
    label: 'Students',
    labelUr: 'طلباء',
    href: '/dashboard/students',
    icon: Users,
  },
  {
    label: 'Academics',
    labelUr: 'تعلیم',
    href: '/dashboard/academics',
    icon: GraduationCap,
  },
];

const FOOTER_ITEMS = [
  {
    label: 'Settings',
    labelUr: 'ترتیبات',
    href: '/dashboard/settings',
    icon: Settings,
  },
];

// ── PrincipalSidebar ───────────────────────────────────────────────────

/**
 * PrincipalSidebar — persistent left-hand navigation.
 *
 * Features:
 * - Collapsible via chevron toggle
 * - Active state highlighting based on current pathname
 * - Bilingual labels (EN/UR)
 * - Gradient brand header with school logo area
 */
export function PrincipalSidebar() {
  const [collapsed, setCollapsed] = useState(false);
  const pathname = usePathname();
  const params = useParams();
  const locale = (params?.locale as string) || 'en';
  const isUr = locale === 'ur';

  // Strip locale prefix for matching
  const pathWithoutLocale = pathname?.replace(/^\/[a-z]{2}/, '') || '';

  const isActive = useCallback(
    (href: string) => {
      return pathWithoutLocale === href || pathWithoutLocale.startsWith(href + '/');
    },
    [pathWithoutLocale],
  );

  return (
    <aside
      className={clsx(
        'fixed top-0 left-0 z-40 h-screen bg-white border-r border-slate-200 transition-all duration-300 flex flex-col',
        collapsed ? 'w-20' : 'w-64',
      )}
    >
      {/* Brand Header */}
      <div className="relative px-4 py-5 bg-gradient-to-r from-violet-600 to-purple-700">
        <div className="flex items-center gap-3">
          <div className="flex items-center justify-center w-10 h-10 rounded-xl bg-white/20 backdrop-blur-sm shrink-0">
            <GraduationCap className="w-6 h-6 text-white" />
          </div>
          {!collapsed && (
            <div className="overflow-hidden">
              <p className="font-bold text-white text-sm truncate">
                Alpha Test Academy
              </p>
              <p className="text-xs text-violet-200 truncate">
                {isUr ? 'پرنسپل ڈیش بورڈ' : 'Principal Dashboard'}
              </p>
            </div>
          )}
        </div>

        {/* Collapse Toggle */}
        <button
          onClick={() => setCollapsed((p) => !p)}
          className="absolute -right-3 top-1/2 -translate-y-1/2 flex items-center justify-center w-6 h-6 rounded-full bg-white border border-slate-200 shadow-sm text-slate-500 hover:text-violet-600 transition-colors z-10"
          aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        >
          <ChevronLeft
            className={clsx(
              'w-3.5 h-3.5 transition-transform duration-300',
              collapsed && 'rotate-180',
            )}
          />
        </button>
      </div>

      {/* Nav Links */}
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        {NAV_ITEMS.map((item) => {
          const active = isActive(item.href);
          const label = isUr ? item.labelUr || item.label : item.label;
          return (
            <Link
              key={item.href}
              href={`/${locale}${item.href}`}
              className={clsx(
                'flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all group',
                active
                  ? 'bg-violet-50 text-violet-700 shadow-sm'
                  : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900',
                collapsed && 'justify-center px-0',
              )}
              title={collapsed ? label : undefined}
            >
              <item.icon
                className={clsx(
                  'w-5 h-5 shrink-0 transition-colors',
                  active ? 'text-violet-600' : 'text-slate-400 group-hover:text-slate-600',
                )}
              />
              {!collapsed && <span className="truncate">{label}</span>}
            </Link>
          );
        })}
      </nav>

      {/* Footer Links */}
      <div className="px-3 py-4 border-t border-slate-100">
        {FOOTER_ITEMS.map((item) => {
          const active = isActive(item.href);
          const label = isUr ? item.labelUr || item.label : item.label;
          return (
            <Link
              key={item.href}
              href={`/${locale}${item.href}`}
              className={clsx(
                'flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all group',
                active
                  ? 'bg-violet-50 text-violet-700 shadow-sm'
                  : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900',
                collapsed && 'justify-center px-0',
              )}
              title={collapsed ? label : undefined}
            >
              <item.icon
                className={clsx(
                  'w-5 h-5 shrink-0 transition-colors',
                  active ? 'text-violet-600' : 'text-slate-400 group-hover:text-slate-600',
                )}
              />
              {!collapsed && <span className="truncate">{label}</span>}
            </Link>
          );
        })}
      </div>
    </aside>
  );
}
