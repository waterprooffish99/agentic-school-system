'use client';

import { HITLWidget } from '@/components/hitl/HITLDashboard';
import { DashboardLayout } from '@/components/dashboard/DashboardLayout';
import { KPIGrid } from '@/components/dashboard/KPIGrid';
import { RecentActivity, AttendanceTrends } from '@/components/dashboard/RecentActivity';

/**
 * Principal Dashboard — fully furnished.
 * /en/dashboard/principal
 * /ur/dashboard/principal
 *
 * Layout:
 *   ┌─────────────────────────────────────────────┐
 *   │ Sidebar │ TopBar                            │
 *   │         │ KPI Grid (4 cards)                │
 *   │         │ ┌──────────────┐ ┌──────────────┐ │
 *   │         │ │ Approvals    │ │ Activity     │ │
 *   │         │ └──────────────┘ └──────────────┘ │
 *   │         │ ┌──────────────┐ ┌──────────────┐ │
 *   │         │ │ Trends       │ │ Quick Actions│ │
 *   │         │ └──────────────┘ └──────────────┘ │
 *   └─────────────────────────────────────────────┘
 *
 * The existing HITL Approvals widget and AI Chat are
 * preserved — just wrapped in the new dashboard shell.
 */
export default function PrincipalDashboard() {
  return (
    <DashboardLayout>
      <div className="space-y-6 animate-fade-in">
        {/* KPI Summary Cards */}
        <section aria-label="Key performance indicators">
          <KPIGrid />
        </section>

        {/* Main Widget Grid: Approvals + Activity */}
        <section className="grid grid-cols-1 xl:grid-cols-2 gap-6">
          <div>
            <HITLWidget />
          </div>
          <div>
            <RecentActivity />
          </div>
        </section>

        {/* Secondary Widget Row: Trends + Quick Actions */}
        <section className="grid grid-cols-1 xl:grid-cols-3 gap-6 pb-6">
          <div className="xl:col-span-2">
            <AttendanceTrends />
          </div>
          <div>
            <QuickActions />
          </div>
        </section>
      </div>
    </DashboardLayout>
  );
}

// ── Quick Actions Widget ───────────────────────────────────────────────

import { clsx } from 'clsx';
import {
  Send,
  UserCheck,
  Users,
  FileText,
  Sparkles,
} from 'lucide-react';
import { useParams } from 'next/navigation';

function QuickActions() {
  const params = useParams();
  const locale = (params?.locale as string) || 'en';
  const isUr = locale === 'ur';

  const actions = [
    {
      icon: Send,
      label: isUr ? 'فیس بھیجیں' : 'Submit Fee Request',
      bg: 'bg-gradient-to-br from-violet-500 to-purple-600',
    },
    {
      icon: UserCheck,
      label: isUr ? 'حاضری دیکھیں' : 'View Attendance Report',
      bg: 'bg-gradient-to-br from-emerald-500 to-green-600',
    },
    {
      icon: Users,
      label: isUr ? 'طلباء کی فہرست' : 'Student Directory',
      bg: 'bg-gradient-to-br from-sky-500 to-blue-600',
    },
    {
      icon: FileText,
      label: isUr ? 'رپورٹ بنائیں' : 'Generate Report',
      bg: 'bg-gradient-to-br from-amber-500 to-orange-600',
    },
  ];

  return (
    <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
      <div className="px-5 py-4 bg-gradient-to-r from-amber-50 to-orange-50 border-b border-amber-100">
        <div className="flex items-center gap-3">
          <div className="flex items-center justify-center w-9 h-9 rounded-xl bg-gradient-to-br from-amber-500 to-orange-600 shadow-sm">
            <Sparkles className="w-5 h-5 text-white" />
          </div>
          <h3 className="font-semibold text-slate-800">
            {isUr ? 'فوری اقدامات' : 'Quick Actions'}
          </h3>
        </div>
      </div>

      <div className="p-4 grid grid-cols-1 gap-3">
        {actions.map((a, i) => (
          <button
            key={i}
            className={clsx(
              'flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium text-white',
              'shadow-sm hover:shadow-md transition-all active:scale-[0.98]',
              a.bg,
            )}
          >
            <a.icon className="w-4 h-4" />
            <span>{a.label}</span>
          </button>
        ))}
      </div>
    </div>
  );
}
