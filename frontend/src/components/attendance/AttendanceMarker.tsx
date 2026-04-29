'use client';

import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  Wifi,
  WifiOff,
  BookOpen,
  Sparkles,
  CheckCircle2,
  XCircle,
  Clock,
  Send,
  RefreshCw,
} from 'lucide-react';
import { clsx } from 'clsx';
import {
  queueAttendance,
  getTodayStatus,
  getStudentsByClass,
  type StudentRecord,
} from '@/lib/offline-db';
import { flushQueue, getSyncStatus } from '@/lib/sync-service';

type AttendanceStatus = 'Present' | 'Absent' | 'Late' | 'Leave';

const STATUS_CONFIG: Record<
  AttendanceStatus,
  { label: string; badge: string; avatar: string; icon: typeof CheckCircle2 }
> = {
  Present: {
    label: 'Present',
    badge: 'bg-emerald-100 border-emerald-300 text-emerald-700',
    avatar: 'bg-emerald-500',
    icon: CheckCircle2,
  },
  Absent: {
    label: 'Absent',
    badge: 'bg-rose-100 border-rose-300 text-rose-700',
    avatar: 'bg-rose-500',
    icon: XCircle,
  },
  Late: {
    label: 'Late',
    badge: 'bg-amber-100 border-amber-300 text-amber-700',
    avatar: 'bg-amber-500',
    icon: Clock,
  },
  Leave: {
    label: 'Leave',
    badge: 'bg-sky-100 border-sky-300 text-sky-700',
    avatar: 'bg-sky-500',
    icon: BookOpen,
  },
};

const STATUS_CYCLE: AttendanceStatus[] = ['Present', 'Absent', 'Late', 'Leave'];

/**
 * AttendanceMarker — mobile-first attendance marking UI.
 *
 * UI/UX Design:
 * - Colorful, warm academic theme (emerald, amber, sky, rose)
 * - Education-centric icons (BookOpen, Sparkles for AI assistant)
 * - Large tap targets (min 48px height per student row)
 * - 1-2 taps per student: tap to cycle Present → Absent → Late → Leave
 * - Clear online/offline indicator with friendly icon + color
 * - Sync button shows pending count badge
 * - Zero training required — intuitive color-coded status badges
 */
export function AttendanceMarker() {
  const [isOnline, setIsOnline] = useState(true);
  const [pendingCount, setPendingCount] = useState(0);
  const [syncing, setSyncing] = useState(false);
  const [selectedClass, setSelectedClass] = useState('Class 10');
  const [students, setStudents] = useState<StudentRecord[]>([]);
  const [todayStatuses, setTodayStatuses] = useState<Record<string, AttendanceStatus>>({});
  const [loading, setLoading] = useState(true);

  const today = useMemo(() => new Date().toISOString().split('T')[0], []);

  // ── Connectivity ──────────────────────────────────────────────────

  useEffect(() => {
    const updateOnline = () => setIsOnline(navigator.onLine);
    setIsOnline(navigator.onLine);
    window.addEventListener('online', updateOnline);
    window.addEventListener('offline', updateOnline);
    return () => {
      window.removeEventListener('online', updateOnline);
      window.removeEventListener('offline', updateOnline);
    };
  }, []);

  // ── Load students for selected class ──────────────────────────────

  useEffect(() => {
    let cancelled = false;
    setLoading(true);

    getStudentsByClass(selectedClass, 'A').then((loaded) => {
      if (!cancelled) {
        setStudents(loaded);
        setLoading(false);
      }
    });

    return () => {
      cancelled = true;
    };
  }, [selectedClass]);

  // ── Load today's statuses from local queue ────────────────────────

  useEffect(() => {
    const loadStatuses = async () => {
      const map: Record<string, AttendanceStatus> = {};
      for (const s of students) {
        const record = await getTodayStatus(s.id, today);
        if (record) {
          map[s.id] = record.status;
        }
      }
      setTodayStatuses(map);
    };
    loadStatuses();
  }, [students, today]);

  // ── Sync status polling ───────────────────────────────────────────

  useEffect(() => {
    const poll = async () => {
      try {
        const status = await getSyncStatus();
        setIsOnline(status.isOnline);
        setPendingCount(status.pending);
      } catch {
        // ignore
      }
    };
    poll();
    const interval = setInterval(poll, 5000);
    return () => clearInterval(interval);
  }, []);

  // ── Mark attendance (1-tap cycle) ─────────────────────────────────

  const handleMark = useCallback(
    async (student: StudentRecord) => {
      const current = todayStatuses[student.id];
      const currentIndex = current ? STATUS_CYCLE.indexOf(current) : -1;
      const nextStatus = STATUS_CYCLE[(currentIndex + 1) % STATUS_CYCLE.length];

      await queueAttendance(
        student.id,
        student.fullName,
        student.className,
        student.section,
        today,
        nextStatus,
      );

      setTodayStatuses((prev) => ({ ...prev, [student.id]: nextStatus }));
      setPendingCount((c) => c + 1);
    },
    [todayStatuses, today],
  );

  // ── Manual sync ───────────────────────────────────────────────────

  const handleSync = useCallback(async () => {
    setSyncing(true);
    try {
      const result = await flushQueue();
      setPendingCount((c) => Math.max(0, c - result.synced));
    } catch {
      // Error handled by sync service
    } finally {
      setSyncing(false);
    }
  }, []);

  // ── Computed ──────────────────────────────────────────────────────

  const markedCount = Object.keys(todayStatuses).length;
  const unmarkedCount = students.length - markedCount;

  return (
    <div className="min-h-screen bg-gradient-to-b from-sky-50 via-white to-amber-50">
      {/* ── Header ─────────────────────────────────────────────── */}
      <header className="sticky top-0 z-10 backdrop-blur-md bg-white/80 border-b border-sky-100">
        <div className="max-w-2xl mx-auto px-4 py-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              {/* AI Mentor Icon — education-centric, not robotic */}
              <div className="flex items-center justify-center w-10 h-10 rounded-xl bg-gradient-to-br from-amber-400 to-orange-500 shadow-md">
                <Sparkles className="w-5 h-5 text-white" />
              </div>
              <div>
                <h1 className="text-lg font-bold text-slate-800">Attendance</h1>
                <p className="text-xs text-slate-500">
                  {selectedClass} • Section A • {today}
                </p>
              </div>
            </div>

            <div className="flex items-center gap-2">
              {/* Online/Offline Indicator */}
              <div
                className={clsx(
                  'flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium transition-colors',
                  isOnline
                    ? 'bg-emerald-100 text-emerald-700'
                    : 'bg-amber-100 text-amber-700',
                )}
              >
                {isOnline ? (
                  <Wifi className="w-3.5 h-3.5" />
                ) : (
                  <WifiOff className="w-3.5 h-3.5" />
                )}
                {isOnline ? 'Online' : 'Offline'}
              </div>

              {/* Sync Button */}
              <button
                onClick={handleSync}
                disabled={syncing || pendingCount === 0 || !isOnline}
                className={clsx(
                  'relative flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium transition-all',
                  pendingCount > 0 && isOnline
                    ? 'bg-gradient-to-r from-sky-500 to-blue-600 text-white shadow-md hover:shadow-lg'
                    : 'bg-slate-100 text-slate-400 cursor-not-allowed',
                )}
                aria-label={`Sync ${pendingCount} pending records`}
              >
                {syncing ? (
                  <RefreshCw className="w-3.5 h-3.5 animate-spin" />
                ) : (
                  <Send className="w-3.5 h-3.5" />
                )}
                Sync
                {pendingCount > 0 && (
                  <span className="absolute -top-1.5 -right-1.5 w-5 h-5 rounded-full bg-rose-500 text-white text-[10px] font-bold flex items-center justify-center">
                    {pendingCount}
                  </span>
                )}
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* ── Progress Bar ───────────────────────────────────────── */}
      <div className="max-w-2xl mx-auto px-4 py-3">
        <div className="flex items-center justify-between text-xs text-slate-500 mb-1.5">
          <span>
            {markedCount} marked • {unmarkedCount} remaining
          </span>
          <span className="font-medium text-sky-600">
            {students.length > 0 ? Math.round((markedCount / students.length) * 100) : 0}%
          </span>
        </div>
        <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
          <div
            className="h-full bg-gradient-to-r from-emerald-400 to-sky-500 rounded-full transition-all duration-500"
            style={{
              width: `${students.length > 0 ? (markedCount / students.length) * 100 : 0}%`,
            }}
          />
        </div>
      </div>

      {/* ── Class Selector ─────────────────────────────────────── */}
      <div className="max-w-2xl mx-auto px-4 pb-3">
        <div className="flex gap-2 overflow-x-auto pb-1">
          {['Class 9', 'Class 10', 'Class 11', 'Class 12'].map((cls) => (
            <button
              key={cls}
              onClick={() => setSelectedClass(cls)}
              className={clsx(
                'px-4 py-2 rounded-xl text-sm font-medium whitespace-nowrap transition-all',
                selectedClass === cls
                  ? 'bg-gradient-to-r from-sky-500 to-blue-600 text-white shadow-md'
                  : 'bg-white text-slate-600 border border-slate-200 hover:border-sky-300',
              )}
            >
              {cls}
            </button>
          ))}
        </div>
      </div>

      {/* ── Student List ───────────────────────────────────────── */}
      <div className="max-w-2xl mx-auto px-4 pb-24">
        {loading ? (
          <div className="space-y-3">
            {Array.from({ length: 8 }).map((_, i) => (
              <div key={i} className="h-16 bg-slate-100 rounded-xl animate-pulse" />
            ))}
          </div>
        ) : students.length === 0 ? (
          <div className="text-center py-16">
            <BookOpen className="w-12 h-12 text-slate-300 mx-auto mb-3" />
            <p className="text-slate-500 font-medium">No students found</p>
            <p className="text-sm text-slate-400 mt-1">
              Try selecting a different class or section
            </p>
          </div>
        ) : (
          <div className="space-y-2">
            {students.map((student) => {
              const status = todayStatuses[student.id];
              const config = status ? STATUS_CONFIG[status] : null;
              const Icon = config?.icon;

              return (
                <button
                  key={student.id}
                  onClick={() => handleMark(student)}
                  className={clsx(
                    'w-full flex items-center gap-3 px-4 py-3.5 rounded-xl border-2 transition-all duration-200',
                    'min-h-[60px] active:scale-[0.98]',
                    config
                      ? `bg-white ${config.badge.split(' ').filter((c) => c.startsWith('border-')).join(' ')}`
                      : 'bg-white border-slate-200 hover:border-sky-300 hover:bg-sky-50',
                  )}
                  aria-label={`${student.fullName}: ${status || 'Tap to mark'}`}
                >
                  {/* Avatar */}
                  <div
                    className={clsx(
                      'flex items-center justify-center w-10 h-10 rounded-full font-bold text-sm text-white shrink-0',
                      config ? config.avatar : 'bg-slate-200 text-slate-500',
                    )}
                  >
                    {student.fullName.charAt(0).toUpperCase()}
                  </div>

                  {/* Name */}
                  <div className="flex-1 text-left">
                    <p className="font-semibold text-sm text-slate-800">
                      {student.fullName}
                    </p>
                    <p className="text-xs text-slate-400">ID: {student.studentId}</p>
                  </div>

                  {/* Status Badge */}
                  {Icon && config ? (
                    <div className={clsx('flex items-center gap-1.5 px-3 py-1.5 rounded-full border text-sm font-semibold', config.badge)}>
                      <Icon className="w-4 h-4" />
                      <span>{config.label}</span>
                    </div>
                  ) : (
                    <span className="text-xs text-slate-400">Tap to mark</span>
                  )}
                </button>
              );
            })}
          </div>
        )}
      </div>

      {/* ── Offline Banner ─────────────────────────────────────── */}
      {!isOnline && pendingCount > 0 && (
        <div className="fixed bottom-0 left-0 right-0 z-20">
          <div className="max-w-2xl mx-auto px-4 pb-4">
            <div className="bg-gradient-to-r from-amber-500 to-orange-500 text-white rounded-2xl shadow-xl p-4 flex items-center gap-3">
              <WifiOff className="w-5 h-5 shrink-0" />
              <div className="flex-1">
                <p className="font-semibold text-sm">You&#39;re offline</p>
                <p className="text-xs text-amber-100">
                  {pendingCount} record{pendingCount !== 1 ? 's' : ''} will sync when you&#39;re back online
                </p>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
