'use client';

import { clsx } from 'clsx';
import {
  Users,
  ClipboardCheck,
  DollarSign,
  TrendingUp,
  type LucideIcon,
} from 'lucide-react';
import { useParams } from 'next/navigation';

// ── Types ────────────────────────────────────────────────────────────────

interface KPICardProps {
  icon: LucideIcon;
  label: string;
  labelUr?: string;
  value: string;
  trend?: { value: string; positive: boolean };
  gradient: string;
  iconBg: string;
}

// ── KPI Card ─────────────────────────────────────────────────────────────

/**
 * KPICard — glassmorphism summary card.
 *
 * Uses backdrop-blur and semi-transparent backgrounds
 * for a frosted-glass effect.
 */
function KPICard({ icon: Icon, label, labelUr, value, trend, gradient, iconBg }: KPICardProps) {
  const params = useParams();
  const locale = (params?.locale as string) || 'en';
  const displayLabel = locale === 'ur' ? labelUr || label : label;

  return (
    <div
      className={clsx(
        'relative overflow-hidden rounded-2xl border border-white/40 backdrop-blur-md',
        'bg-white/60 shadow-lg hover:shadow-xl transition-all duration-300 group',
      )}
    >
      {/* Decorative gradient blob */}
      <div
        className={clsx(
          'absolute -top-6 -right-6 w-24 h-24 rounded-full blur-2xl opacity-20 group-hover:opacity-30 transition-opacity',
          gradient,
        )}
      />

      <div className="relative px-5 py-5">
        <div className="flex items-start justify-between">
          {/* Icon */}
          <div className={clsx('flex items-center justify-center w-11 h-11 rounded-xl shadow-sm', iconBg)}>
            <Icon className="w-5 h-5 text-white" />
          </div>

          {/* Trend Badge */}
          {trend && (
            <div
              className={clsx(
                'flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium',
                trend.positive
                  ? 'bg-emerald-100 text-emerald-700'
                  : 'bg-rose-100 text-rose-700',
              )}
            >
              <TrendingUp
                className={clsx(
                  'w-3 h-3',
                  !trend.positive && 'rotate-180',
                )}
              />
              {trend.value}
            </div>
          )}
        </div>

        {/* Value */}
        <p
          className={clsx(
            'mt-4 text-2xl font-extrabold bg-clip-text text-transparent',
            gradient,
          )}
        >
          {value}
        </p>

        {/* Label */}
        <p className="mt-1 text-sm text-slate-500 font-medium">{displayLabel}</p>
      </div>
    </div>
  );
}

// ── KPI Grid ─────────────────────────────────────────────────────────────

const CARDS: KPICardProps[] = [
  {
    icon: Users,
    label: 'Total Students',
    labelUr: 'کل طلباء',
    value: '1,250',
    trend: { value: '+12%', positive: true },
    gradient: 'from-violet-600 to-purple-600',
    iconBg: 'bg-gradient-to-br from-violet-500 to-purple-600',
  },
  {
    icon: ClipboardCheck,
    label: "Today's Attendance",
    labelUr: 'آج کی حاضری',
    value: '94%',
    trend: { value: '+2.1%', positive: true },
    gradient: 'from-emerald-500 to-green-600',
    iconBg: 'bg-gradient-to-br from-emerald-500 to-green-600',
  },
  {
    icon: DollarSign,
    label: 'Pending Revenue',
    labelUr: 'زیر التواء آمدنی',
    value: 'PKR 245K',
    trend: { value: '-3.2%', positive: false },
    gradient: 'from-amber-500 to-orange-600',
    iconBg: 'bg-gradient-to-br from-amber-500 to-orange-600',
  },
  {
    icon: TrendingUp,
    label: 'Approval Queue',
    labelUr: 'منظوری کی قطار',
    value: '7',
    gradient: 'from-sky-500 to-blue-600',
    iconBg: 'bg-gradient-to-br from-sky-500 to-blue-600',
  },
];

/**
 * KPIGrid — row of 4 summary cards.
 */
export function KPIGrid() {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
      {CARDS.map((card, i) => (
        <KPICard key={i} {...card} />
      ))}
    </div>
  );
}
