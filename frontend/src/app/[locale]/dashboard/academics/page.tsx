'use client';

import { useEffect, useState } from 'react';
import {
  GraduationCap,
  BookOpen,
  Calendar,
  Clock,
  Users,
  FileText,
  Loader2, // Added for loading indicator
} from 'lucide-react';
import { DashboardLayout } from '@/components/dashboard/DashboardLayout';
import { useParams } from 'next/navigation';
import { fetchClasses, ClassSectionTeacherRead } from '@/lib/api'; // Import fetchClasses and schema

// ── Mock Data (UPCOMING_EVENTS remains, CLASSES will be replaced) ───────────────────

const UPCOMING_EVENTS = [
  { title: 'Science Exhibition', date: 'Apr 15', icon: FileText, color: 'from-violet-500 to-purple-600' },
  { title: 'Mid-Term Exams Begin', date: 'Apr 22', icon: Calendar, color: 'from-rose-500 to-pink-600' },
  { title: 'Parent-Teacher Meeting', date: 'Apr 28', icon: Users, color: 'from-emerald-500 to-green-600' },
  { title: 'Sports Day', date: 'May 5', icon: Clock, color: 'from-amber-500 to-orange-600' },
];

// ── Page ─────────────────────────────────────────────────────────────────

export default function AcademicsPage() {
  const params = useParams();
  const locale = (params?.locale as string) || 'en';
  const isUr = locale === 'ur';

  const [classes, setClasses] = useState<ClassSectionTeacherRead[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const getClasses = async () => {
      try {
        setLoading(true);
        const data = await fetchClasses();
        setClasses(data);
      } catch (err) {
        console.error('Failed to fetch classes:', err);
        setError('Failed to load academic classes.');
      } finally {
        setLoading(false);
      }
    };
    getClasses();
  }, []);

  return (
    <DashboardLayout>
      <div className="space-y-6 animate-fade-in">
        {/* Header */}
        <div>
          <div className="flex items-center gap-3">
            <div className="flex items-center justify-center w-11 h-11 rounded-xl bg-gradient-to-br from-violet-500 to-purple-600 shadow-sm">
              <GraduationCap className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-slate-800">
                {isUr ? 'تعلیم' : 'Academics'}
              </h1>
              <p className="text-sm text-slate-500">
                {isUr ? 'کلاسز، مضامین اور تعلیمی کیلنڈر' : 'Classes, subjects, and academic calendar'}
              </p>
            </div>
          </div>
        </div>

        {/* Classes Grid */}
        <section>
          <h2 className="text-sm font-semibold text-slate-500 uppercase tracking-wider mb-3">
            {isUr ? 'کلاسز اور سیکشنز' : 'Classes & Sections'}
          </h2>
          {loading ? (
            <div className="flex justify-center items-center h-40">
              <Loader2 className="h-8 w-8 animate-spin text-violet-500" />
              <p className="ml-3 text-slate-600">{isUr ? 'کلاسز لوڈ ہو رہی ہیں...' : 'Loading classes...'}</p>
            </div>
          ) : error ? (
            <div className="text-center text-red-500">{error}</div>
          ) : classes.length === 0 ? (
            <div className="text-center text-slate-500">
              {isUr ? 'کوئی کلاس دستیاب نہیں ہے۔' : 'No classes available.'}
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
              {classes.map((cls) => (
                <div
                  key={cls.id}
                  className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden hover:shadow-md transition-all group"
                >
                  <div className="px-5 py-4 bg-gradient-to-r from-violet-50 to-purple-50 border-b border-violet-100">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <div className="flex items-center justify-center w-9 h-9 rounded-xl bg-gradient-to-br from-violet-500 to-purple-600 text-white font-bold text-sm">
                          {cls.class_name.replace('Class ', '')}{cls.section}
                        </div>
                        <div>
                          <p className="font-semibold text-slate-800">{cls.class_name} — {cls.section}</p>
                          <p className="text-xs text-slate-500">{cls.academic_year}</p>
                        </div>
                      </div>
                      {/* Students count not available from current API, so removed or made static */}
                      {/* <div className="flex items-center gap-1 text-xs text-slate-500">
                        <Users className="w-3.5 h-3.5" />
                        {cls.students}
                      </div> */}
                    </div>
                  </div>
                  <div className="px-5 py-4 space-y-3">
                    <div className="flex items-center gap-2 text-sm text-slate-600">
                      <BookOpen className="w-4 h-4 text-slate-400" />
                      <span className="truncate">{cls.teacher_full_name || 'N/A'}</span>
                    </div>
                    {/* Subjects are not available from the current API */}
                    {/* <div>
                      <p className="text-xs text-slate-400 mb-1.5">Subjects</p>
                      <div className="flex flex-wrap gap-1.5">
                        {cls.subjects.map((sub) => (
                          <span
                            key={sub}
                            className="px-2 py-0.5 rounded-md bg-slate-100 text-xs text-slate-600 font-medium"
                          >
                            {sub}
                          </span>
                        ))}
                      </div>
                    </div> */}
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>

        {/* Upcoming Events */}
        <section>
          <h2 className="text-sm font-semibold text-slate-500 uppercase tracking-wider mb-3">
            {isUr ? 'آنے والے واقعات' : 'Upcoming Events'}
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
            {UPCOMING_EVENTS.map((ev, i) => (
              <div
                key={i}
                className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden hover:shadow-md transition-all group"
              >
                <div className={`px-4 py-3 bg-gradient-to-r ${ev.color}`}>
                  <div className="flex items-center gap-2.5">
                    <div className="flex items-center justify-center w-8 h-8 rounded-lg bg-white/20">
                      <ev.icon className="w-4 h-4 text-white" />
                    </div>
                    <p className="font-semibold text-white text-sm">{ev.title}</p>
                  </div>
                </div>
                <div className="px-4 py-3">
                  <p className="text-xs text-slate-500">{ev.date}</p>
                </div>
              </div>
            ))}
          </div>
        </section>
      </div>
    </DashboardLayout>
  );
}
