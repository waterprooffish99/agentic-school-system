'use client';

import { clsx } from 'clsx';
import {
  Clock,
  FileText,
  DollarSign,
  UserCheck,
  UserX,
  Users,
  BarChart3,
  ChevronRight,
} from 'lucide-react';
import { useParams } from 'next/navigation';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts';

// ── Types ────────────────────────────────────────────────────────────────

interface ActivityItem {
  icon: typeof FileText;
  iconBg: string;
  title: string;
  titleUr?: string;
  subtitle: string;
  time: string;
}

// ── Mock Data ────────────────────────────────────────────────────────────

const ACTIVITIES: ActivityItem[] = [
  {
    icon: DollarSign,
    iconBg: 'bg-gradient-to-br from-emerald-500 to-green-600',
    title: 'Fee waiver approved',
    titleUr: 'فیس میں چھوٹ منظور',
    subtitle: 'PKR 5,000 — Ahmed Ali, Class 10',
    time: '2m ago',
  },
  {
    icon: UserCheck,
    iconBg: 'bg-gradient-to-br from-sky-500 to-blue-600',
    title: 'Attendance synced',
    titleUr: 'حاضری مطابقت پذیر',
    subtitle: '47 records from Mr. Asad Khan',
    time: '15m ago',
  },
  {
    icon: Users,
    iconBg: 'bg-gradient-to-br from-violet-500 to-purple-600',
    title: 'New student enrolled',
    titleUr: 'نئے طالب علم کا اندراج',
    subtitle: 'Zainab Malik — Class 10A',
    time: '1h ago',
  },
  {
    icon: UserX,
    iconBg: 'bg-gradient-to-br from-amber-500 to-orange-600',
    title: 'Transaction rejected',
    titleUr: 'لین مسترد',
    subtitle: 'Late fee waiver — parent request',
    time: '3h ago',
  },
  {
    icon: FileText,
    iconBg: 'bg-gradient-to-br from-rose-500 to-pink-600',
    title: 'Lesson plan submitted',
    titleUr: 'سبق کی منصوبہ بندی جمع',
    subtitle: 'Science Week plan by Mr. Khan',
    time: '5h ago',
  },
];

// ── RecentActivity Widget ────────────────────────────────────────────────

/**
 * RecentActivity — placeholder activity feed.
 *
 * Shows a timeline of recent school events.
 * Currently uses mock data; will be wired to
 * the backend audit log / activity stream endpoint.
 */
export function RecentActivity() {
  const params = useParams();
  const locale = (params?.locale as string) || 'en';
  const isUr = locale === 'ur';

  return (
    <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
      {/* Widget Header */}
      <div className="px-5 py-4 bg-gradient-to-r from-sky-50 to-violet-50 border-b border-slate-100 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="flex items-center justify-center w-9 h-9 rounded-xl bg-gradient-to-br from-sky-500 to-violet-600 shadow-sm">
            <Clock className="w-5 h-5 text-white" />
          </div>
          <div>
            <h3 className="font-semibold text-slate-800">
              {isUr ? 'حالیہ سرگرمیاں' : 'Recent Activity'}
            </h3>
            <p className="text-xs text-slate-500">
              {isUr ? 'آج کی تازہ ترین' : 'Latest updates today'}
            </p>
          </div>
        </div>
      </div>

      {/* Activity List */}
      <div className="divide-y divide-slate-50">
        {ACTIVITIES.map((item, i) => (
          <div
            key={i}
            className="flex items-start gap-3 px-5 py-3.5 hover:bg-slate-50/50 transition-colors group cursor-pointer"
          >
            {/* Icon */}
            <div className={clsx('flex items-center justify-center w-9 h-9 rounded-xl shrink-0', item.iconBg)}>
              <item.icon className="w-4 h-4 text-white" />
            </div>

            {/* Content */}
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-slate-700 truncate">
                {isUr ? item.titleUr || item.title : item.title}
              </p>
              <p className="text-xs text-slate-400 mt-0.5 truncate">{item.subtitle}</p>
            </div>

            {/* Time + Chevron */}
            <div className="flex items-center gap-1 shrink-0 pt-0.5">
              <span className="text-xs text-slate-400">{item.time}</span>
              <ChevronRight className="w-3.5 h-3.5 text-slate-300 group-hover:text-slate-500 transition-colors" />
            </div>
          </div>
        ))}
      </div>

      {/* Footer */}
      <div className="px-5 py-3 bg-slate-50/50 border-t border-slate-100 flex items-center justify-center">
        <button className="flex items-center gap-1.5 text-sm text-violet-600 hover:text-violet-700 font-medium transition-colors">
          {isUr ? 'تمام سرگرمیاں دیکھیں' : 'View all activity'}
          <ChevronRight className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}

// ── AttendanceTrends Placeholder ─────────────────────────────────────────

/**
 * AttendanceTrends — interactive chart powered by Recharts.
 *
 * Shows weekly attendance breakdown (Present vs Absent) with
 * realistic MVP data. Will be wired to backend stats endpoint.
 */
export function AttendanceTrends() {
  const params = useParams();
  const locale = (params?.locale as string) || 'en';
  const isUr = locale === 'ur';

  // Realistic MVP data — last 7 school days
  const data = [
    { day: isUr ? 'پیر' : 'Mon', present: 118, absent: 7, late: 3 },
    { day: isUr ? 'منگل' : 'Tue', present: 114, absent: 11, late: 5 },
    { day: isUr ? 'بدھ' : 'Wed', present: 110, absent: 14, late: 4 },
    { day: isUr ? 'جمعرات' : 'Thu', present: 120, absent: 5, late: 3 },
    { day: isUr ? 'جمعہ' : 'Fri', present: 102, absent: 20, late: 6 },
    { day: isUr ? 'پیر' : 'Mon', present: 116, absent: 8, late: 4 },
    { day: isUr ? 'منگل' : 'Tue', present: 119, absent: 6, late: 3 },
  ];

  const totalPresent = data.reduce((s, d) => s + d.present, 0);
  const totalAbsent = data.reduce((s, d) => s + d.absent, 0);
  const avgRate = ((totalPresent / (totalPresent + totalAbsent)) * 100).toFixed(1);

  return (
    <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
      {/* Widget Header */}
      <div className="px-5 py-4 bg-gradient-to-r from-emerald-50 to-green-50 border-b border-emerald-100 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="flex items-center justify-center w-9 h-9 rounded-xl bg-gradient-to-br from-emerald-500 to-green-600 shadow-sm">
            <BarChart3 className="w-5 h-5 text-white" />
          </div>
          <div>
            <h3 className="font-semibold text-slate-800">
              {isUr ? 'حاضری کا رجحان' : 'Attendance Trends'}
            </h3>
            <p className="text-xs text-slate-500">
              {isUr ? `اوسط شرح: ${avgRate}%` : `Average rate: ${avgRate}%`}
            </p>
          </div>
        </div>
      </div>

      {/* Chart */}
      <div className="p-5">
        <div className="h-52 min-h-[200px]" style={{ minWidth: 0 }}>
          <ResponsiveContainer width="100%" height="100%" minHeight={200}>
            <BarChart data={data} margin={{ top: 5, right: 10, left: -10, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
              <XAxis
                dataKey="day"
                axisLine={false}
                tickLine={false}
                tick={{ fontSize: 11, fill: '#94a3b8' }}
              />
              <YAxis
                axisLine={false}
                tickLine={false}
                tick={{ fontSize: 11, fill: '#94a3b8' }}
              />
              <Tooltip
                contentStyle={{
                  borderRadius: '12px',
                  border: '1px solid #e2e8f0',
                  boxShadow: '0 4px 12px rgba(0,0,0,0.08)',
                  fontSize: '12px',
                }}
                formatter={(value, name) => {
                  const labels: Record<string, string> = {
                    present: isUr ? 'حاضر' : 'Present',
                    absent: isUr ? 'غیر حاضر' : 'Absent',
                    late: isUr ? 'تاخیر' : 'Late',
                  };
                  const key = typeof name === 'string' ? name : '';
                  return [value, labels[key] || key];
                }}
              />
              <Bar dataKey="present" stackId="a" fill="#10b981" radius={[0, 0, 0, 0]} />
              <Bar dataKey="late" stackId="a" fill="#f59e0b" radius={[0, 0, 0, 0]} />
              <Bar dataKey="absent" stackId="a" fill="#f43f5e" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Legend */}
        <div className="mt-3 flex items-center justify-center gap-6 text-xs text-slate-500">
          <span className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500" />
            {isUr ? 'حاضر' : 'Present'}
          </span>
          <span className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-amber-500" />
            {isUr ? 'تاخیر' : 'Late'}
          </span>
          <span className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-rose-500" />
            {isUr ? 'غیر حاضر' : 'Absent'}
          </span>
        </div>
      </div>
    </div>
  );
}
