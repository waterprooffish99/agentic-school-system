'use client';

import { useCallback, useEffect, useState } from 'react';
import {
  Users,
  Search,
  GraduationCap,
  BookOpen,
  RefreshCw,
} from 'lucide-react';
import { DashboardLayout } from '@/components/dashboard/DashboardLayout';
import { useParams } from 'next/navigation';
import {
  fetchStudents,
  StudentListItem,
} from '@/lib/api';
import { StudentDetailPanel } from '@/components/students/StudentDetailPanel';

import clsx from 'clsx';
import toast, { Toaster } from 'react-hot-toast';
import { useDebounce } from '@/lib/hooks';

// ── Page ─────────────────────────────────────────────────────────────────

export default function StudentsPage() {
  const params = useParams();
  const locale = (params?.locale as string) || 'en';
  const isUr = locale === 'ur';

  const [students, setStudents] = useState<StudentListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedStudentId, setSelectedStudentId] = useState<string | null>(null);

  const debouncedSearchQuery = useDebounce(searchQuery, 300);

  const loadStudents = useCallback(async () => {
    setLoading(true);
    try {
      const data = await fetchStudents({ search_query: debouncedSearchQuery });
      setStudents(data);
    } catch (err) { // Changed to err
      console.error("Fetch failed:", err); // Explicitly use err
      toast.error('Failed to load students.');
      setStudents([]);
    } finally {
      setLoading(false);
    }
  }, [debouncedSearchQuery]);

  useEffect(() => {
    loadStudents();
  }, [loadStudents]);

  const handleStudentClick = (studentId: string) => {
    setSelectedStudentId(studentId);
  };

  const handleCloseDetailPanel = () => {
    setSelectedStudentId(null);
  };

  return (
    <DashboardLayout>
      <Toaster />
      <div className="space-y-6 animate-fade-in">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="flex items-center justify-center w-11 h-11 rounded-xl bg-gradient-to-br from-sky-500 to-blue-600 shadow-sm">
              <Users className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-slate-800">
                {isUr ? 'طلباء' : 'Students'}
              </h1>
              <p className="text-sm text-slate-500">
                {isUr ? 'طالب علموں کی ڈائریکٹری' : 'Student directory and records'}
              </p>
            </div>
          </div>
          <button
            onClick={loadStudents}
            className="flex items-center gap-2 px-4 py-2 rounded-xl border border-slate-200 text-sm text-slate-600 hover:bg-slate-50 transition-colors"
          >
            <RefreshCw className={clsx('w-4 h-4', loading && 'animate-spin')} />
            Refresh
          </button>
        </div>

        {/* Search Bar */}
        <div className="flex items-center gap-3 flex-wrap">
          <div className="relative flex-1 min-w-[240px]">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder={isUr ? 'طالب علم تلاش کریں...' : 'Search students...'}
              className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-200 text-sm focus:outline-none focus:ring-2 focus:ring-sky-400 focus:border-transparent text-slate-900 bg-white placeholder-slate-400"
            />
          </div>
          {/* Removed class filter for now as backend doesn't support it directly in list_students yet */}
        </div>

        {/* Student Cards Grid */}
        {loading ? (
           <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
              {Array.from({ length: 6 }).map((_, i) => (
                <div key={i} className="h-48 bg-slate-100 rounded-2xl animate-pulse" />
              ))}
            </div>
        ) : students.length === 0 ? (
          <div className="text-center py-16 bg-white rounded-2xl border border-slate-200">
            <Users className="w-12 h-12 text-slate-300 mx-auto mb-3" />
            <p className="text-slate-500 font-medium">
              {isUr ? 'کوئی طالب علم نہیں ملا' : 'No students found'}
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
            {students.map((s) => (
              <div
                key={s.id}
                onClick={() => handleStudentClick(s.id)}
                className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden hover:shadow-md transition-all group cursor-pointer"
              >
                <div className="px-5 py-4 bg-gradient-to-r from-sky-50 to-violet-50 border-b border-slate-100">
                  <div className="flex items-center gap-3">
                    <div className="flex items-center justify-center w-11 h-11 rounded-xl bg-gradient-to-br from-sky-500 to-blue-600 text-white font-bold text-sm">
                      {s.full_name.split(' ').map((n) => n[0]).join('')}
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="font-semibold text-slate-800 truncate">{s.full_name}</p>
                      <p className="text-xs text-slate-500 font-mono">{s.student_id}</p>
                    </div>
                  </div>
                </div>
                <div className="px-5 py-4 space-y-2">
                  <div className="flex items-center gap-2 text-sm text-slate-600">
                    <GraduationCap className="w-4 h-4 text-slate-400" />
                    <span>{s.class_name} — Section {s.section}</span>
                  </div>
                  {s.gpa !== undefined && s.gpa !== null && (
                    <div className="flex items-center gap-2 text-sm text-slate-600">
                      <BookOpen className="w-4 h-4 text-slate-400" />
                      <span>GPA: <strong className="text-slate-800">{s.gpa.toFixed(1)}</strong></span>
                    </div>
                  )}
                  {/* Parent name is in detail view only */}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      <StudentDetailPanel studentId={selectedStudentId} onClose={handleCloseDetailPanel} />
    </DashboardLayout>
  );
}
