'use client';

import { useCallback, useEffect, useState } from 'react';
import { clsx } from 'clsx';
import {
  ClipboardCheck,
  User,
  Calendar,
  RefreshCw,
  CheckCircle2,
  XCircle,
  Clock,
} from 'lucide-react';
import { DashboardLayout } from '@/components/dashboard/DashboardLayout';
import { fetchAttendance, createAttendance, type AttendanceRecord } from '@/lib/api';

// ── Types ────────────────────────────────────────────────────────────────

const STATUS_CONFIG: Record<string, { label: string; bg: string; text: string; icon: typeof CheckCircle2 }> = {
  Present: { label: 'Present', bg: 'bg-emerald-100', text: 'text-emerald-700', icon: CheckCircle2 },
  Absent: { label: 'Absent', bg: 'bg-rose-100', text: 'text-rose-700', icon: XCircle },
  Late: { label: 'Late', bg: 'bg-amber-100', text: 'text-amber-700', icon: Clock },
  Leave: { label: 'Leave', bg: 'bg-sky-100', text: 'text-sky-700', icon: Calendar },
};

const STATUS_ORDER = ['Present', 'Absent', 'Late', 'Leave'] as const;

// ── Page ─────────────────────────────────────────────────────────────────

export default function AttendancePage() {
  const [records, setRecords] = useState<AttendanceRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState<string | null>(null);
  const [filter, setFilter] = useState<string>('');
  const [dateFilter, setDateFilter] = useState<string>(new Date().toISOString().split('T')[0]);
  const [error, setError] = useState<string | null>(null);

  const loadAttendance = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchAttendance({
        date: dateFilter || undefined,
        limit: 200,
      });
      setRecords(data);
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Failed to load attendance';
      setError(msg);
      setRecords([]);
    } finally {
      setLoading(false);
    }
  }, [dateFilter]);

  useEffect(() => {
    loadAttendance();
  }, [loadAttendance]);

  const handleStatusToggle = useCallback(
    async (studentId: string, newStatus: string) => {
      setSaving(`${studentId}-${newStatus}`);
      try {
        await createAttendance({
          student_id: studentId,
          date: dateFilter,
          status: newStatus as AttendanceRecord['status'],
        });
        // Optimistic update
        setRecords((prev) => {
          const existing = prev.findIndex(
            (r) => r.student_id === studentId && r.date === dateFilter,
          );
          if (existing >= 0) {
            const updated = [...prev];
            updated[existing] = { ...updated[existing], status: newStatus as AttendanceRecord['status'] };
            return updated;
          }
          return [
            ...prev,
            {
              id: `temp-${studentId}`,
              tenant_id: '',
              student_id: studentId,
              date: dateFilter,
              status: newStatus as AttendanceRecord['status'],
              recorded_by: '',
              is_synced: true,
              client_timestamp: new Date().toISOString(),
              created_at: new Date().toISOString(),
            },
          ];
        });
      } catch (err) {
        const msg = err instanceof Error ? err.message : 'Failed to update';
        setError(msg);
        setTimeout(() => setError(null), 3000);
      } finally {
        setSaving(null);
      }
    },
    [dateFilter],
  );

  const filtered = filter
    ? records.filter((r) => r.status === filter)
    : records;

  const counts = {
    Present: records.filter((r) => r.status === 'Present').length,
    Absent: records.filter((r) => r.status === 'Absent').length,
    Late: records.filter((r) => r.status === 'Late').length,
    Leave: records.filter((r) => r.status === 'Leave').length,
  };

  // Group records by student for today's view
  const studentMap = new Map<string, AttendanceRecord>();
  for (const r of records) {
    const key = r.student_id;
    if (!studentMap.has(key) || r.date === dateFilter) {
      studentMap.set(key, r);
    }
  }
  const todayRecords = Array.from(studentMap.values());

  return (
    <DashboardLayout>
      <div className="space-y-6 animate-fade-in">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="flex items-center justify-center w-11 h-11 rounded-xl bg-gradient-to-br from-emerald-500 to-green-600 shadow-sm">
              <ClipboardCheck className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-slate-800">Attendance</h1>
              <p className="text-sm text-slate-500">Daily attendance records and statistics</p>
            </div>
          </div>
          <button
            onClick={loadAttendance}
            className="flex items-center gap-2 px-4 py-2 rounded-xl border border-slate-200 text-sm text-slate-600 hover:bg-slate-50 transition-colors"
          >
            <RefreshCw className={clsx('w-4 h-4', loading && 'animate-spin')} />
            Refresh
          </button>
        </div>

        {/* Error Toast */}
        {error && (
          <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-sm flex items-center gap-2">
            <XCircle className="w-4 h-4" />
            {error}
          </div>
        )}

        {/* Summary Cards */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
          {Object.entries(STATUS_CONFIG).map(([key, cfg]) => (
            <button
              key={key}
              onClick={() => setFilter(filter === key ? '' : key)}
              className={clsx(
                'flex items-center gap-3 px-4 py-4 rounded-2xl border transition-all',
                filter === key
                  ? 'border-slate-400 bg-slate-50 shadow-md'
                  : 'border-slate-200 bg-white hover:shadow-sm',
              )}
            >
              <cfg.icon className={clsx('w-5 h-5', cfg.text)} />
              <div className="text-left">
                <p className={clsx('text-2xl font-bold', cfg.text)}>{counts[key as keyof typeof counts]}</p>
                <p className="text-xs text-slate-500">{cfg.label}</p>
              </div>
            </button>
          ))}
        </div>

        {/* Date Filter */}
        <div className="flex items-center gap-3">
          <label className="text-sm text-slate-600 font-medium">Date:</label>
          <input
            key={dateFilter}
            type="date"
            value={dateFilter}
            onChange={(e) => setDateFilter(e.target.value)}
            className="px-3 py-2 rounded-xl border border-slate-200 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-400"
          />
        </div>

        {/* Data Table */}
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-slate-50 border-b border-slate-100">
                  <th className="text-left px-5 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">Student ID</th>
                  <th className="text-left px-5 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">Date</th>
                  <th className="text-left px-5 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">Status</th>
                  <th className="text-left px-5 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">Quick Toggle</th>
                  <th className="text-left px-5 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">Recorded</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-50">
                {loading ? (
                  <tr><td colSpan={5} className="px-5 py-16 text-center text-slate-400">Loading attendance...</td></tr>
                ) : filtered.length === 0 && todayRecords.length === 0 ? (
                  <tr><td colSpan={5} className="px-5 py-16 text-center text-slate-400">No records found for this date</td></tr>
                ) : (
                  (filter ? filtered : todayRecords).map((r) => {
                    const cfg = STATUS_CONFIG[r.status] || STATUS_CONFIG.Present;
                    const Icon = cfg.icon;
                    const isSaving = saving === `${r.student_id}-${r.status}`;
                    return (
                      <tr key={`${r.student_id}-${r.date}`} className="hover:bg-slate-50/50 transition-colors">
                        <td className="px-5 py-3">
                          <div className="flex items-center gap-2">
                            <div className="w-7 h-7 rounded-full bg-slate-100 flex items-center justify-center">
                              <User className="w-3.5 h-3.5 text-slate-500" />
                            </div>
                            <span className="font-mono text-xs text-slate-600">{r.student_id.slice(0, 8)}…</span>
                          </div>
                        </td>
                        <td className="px-5 py-3 text-slate-600">{r.date}</td>
                        <td className="px-5 py-3">
                          <span className={clsx('inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium', cfg.bg, cfg.text)}>
                            <Icon className="w-3 h-3" />
                            {cfg.label}
                          </span>
                        </td>
                        <td className="px-5 py-3">
                          <div className="flex items-center gap-1">
                            {STATUS_ORDER.map((status) => {
                              const isActive = r.status === status;
                              const sCfg = STATUS_CONFIG[status];
                              const SIcon = sCfg.icon;
                              return (
                                <button
                                  key={status}
                                  onClick={() => !isSaving && handleStatusToggle(r.student_id, status)}
                                  disabled={isSaving || isActive}
                                  className={clsx(
                                    'p-1.5 rounded-lg transition-all',
                                    isActive
                                      ? `${sCfg.bg} ${sCfg.text} shadow-sm`
                                      : 'hover:bg-slate-100 text-slate-400',
                                    isSaving && 'opacity-50 cursor-not-allowed',
                                  )}
                                  title={sCfg.label}
                                >
                                  <SIcon className="w-3.5 h-3.5" />
                                </button>
                              );
                            })}
                          </div>
                        </td>
                        <td className="px-5 py-3 text-slate-400 text-xs">
                          {new Date(r.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                        </td>
                      </tr>
                    );
                  })
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
