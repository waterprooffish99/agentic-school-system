'use client';

import { useEffect, useState } from 'react';
import {
  X,
  GraduationCap,
  BookOpen,
  Mail,
  Hospital,
  AlertTriangle,
  FlaskConical,
} from 'lucide-react';
import { clsx } from 'clsx';
import toast from 'react-hot-toast';
import { fetchStudentById, StudentDetailRead } from '@/lib/api';

interface StudentDetailPanelProps {
  studentId: string | null;
  onClose: () => void;
}

export function StudentDetailPanel({ studentId, onClose }: StudentDetailPanelProps) {
  const [student, setStudent] = useState<StudentDetailRead | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!studentId) {
      setStudent(null);
      return;
    }

    const loadStudent = async () => {
      setLoading(true);
      setError(null);
      try {
        const data = await fetchStudentById(studentId);
        setStudent(data);
      } catch (err) {
        const message = err instanceof Error ? err.message : 'Failed to load student details';
        setError(message);
        toast.error(message);
      } finally {
        setLoading(false);
      }
    };

    loadStudent();
  }, [studentId]);

  return (
    <div
      className={clsx(
        'fixed inset-y-0 right-0 w-full md:w-96 bg-white shadow-lg z-50 transform transition-transform duration-300 ease-in-out',
        studentId ? 'translate-x-0' : 'translate-x-full',
      )}
    >
      <div className="flex items-center justify-between p-4 border-b border-slate-200">
        <h2 className="text-xl font-bold text-slate-800">Student Profile</h2>
        <button
          onClick={onClose}
          className="p-2 rounded-full hover:bg-slate-100 transition-colors"
          aria-label="Close"
        >
          <X className="w-5 h-5 text-slate-500" />
        </button>
      </div>

      <div className="p-4 overflow-y-auto h-[calc(100%-65px)]">
        {loading ? (
          <div className="space-y-4">
            <div className="h-8 w-3/4 bg-slate-100 rounded animate-pulse" />
            <div className="h-6 w-1/2 bg-slate-100 rounded animate-pulse" />
            <div className="h-24 bg-slate-100 rounded animate-pulse" />
          </div>
        ) : error ? (
          <div className="text-center py-10">
            <AlertTriangle className="w-10 h-10 text-rose-400 mx-auto mb-3" />
            <p className="text-rose-600 font-medium text-sm">{error}</p>
          </div>
        ) : student ? (
          <div className="space-y-6">
            {/* Basic Info */}
            <div className="flex items-center gap-4">
              <div className="flex items-center justify-center w-16 h-16 rounded-full bg-sky-100 text-sky-600 font-bold text-lg">
                {student.full_name.split(' ').map((n) => n[0]).join('')}
              </div>
              <div>
                <p className="text-2xl font-bold text-slate-800">{student.full_name}</p>
                <p className="text-sm text-slate-500 font-mono">{student.student_id}</p>
              </div>
            </div>

            {/* Details */}
            <div className="space-y-2 text-slate-600">
              <div className="flex items-center gap-2">
                <GraduationCap className="w-5 h-5 text-slate-400" />
                <span>{student.class_name} — Section {student.section}</span>
              </div>
              <div className="flex items-center gap-2">
                <Mail className="w-5 h-5 text-slate-400" />
                <span>Parent: {student.parent_name || 'N/A'}</span>
              </div>
              {student.academic_record?.gpa && (
                <div className="flex items-center gap-2">
                  <BookOpen className="w-5 h-5 text-slate-400" />
                  <span>GPA: <strong className="text-slate-800">{student.academic_record.gpa.toFixed(2)}</strong></span>
                </div>
              )}
            </div>

            {/* Academic Record */}
            {Object.keys(student.academic_record || {}).length > 0 && (
              <div>
                <h3 className="font-semibold text-slate-800 flex items-center gap-2 mb-2">
                  <FlaskConical className="w-5 h-5 text-slate-500" />
                  Academic Record
                </h3>
                <pre className="bg-slate-50 p-3 rounded-lg text-sm text-slate-700 overflow-x-auto">
                  {JSON.stringify(student.academic_record, null, 2)}
                </pre>
              </div>
            )}

            {/* Medical Info */}
            {Object.keys(student.medical_info || {}).length > 0 && (
              <div>
                <h3 className="font-semibold text-slate-800 flex items-center gap-2 mb-2">
                  <Hospital className="w-5 h-5 text-slate-500" />
                  Medical Information
                </h3>
                <pre className="bg-slate-50 p-3 rounded-lg text-sm text-slate-700 overflow-x-auto">
                  {JSON.stringify(student.medical_info, null, 2)}
                </pre>
              </div>
            )}

            {/* Disciplinary Info */}
            {Object.keys(student.disciplinary_info || {}).length > 0 && (
              <div>
                <h3 className="font-semibold text-slate-800 flex items-center gap-2 mb-2">
                  <AlertTriangle className="w-5 h-5 text-slate-500" />
                  Disciplinary Information
                </h3>
                <pre className="bg-slate-50 p-3 rounded-lg text-sm text-slate-700 overflow-x-auto">
                  {JSON.stringify(student.disciplinary_info, null, 2)}
                </pre>
              </div>
            )}
          </div>
        ) : (
          <div className="text-center py-10 text-slate-400">
            Select a student to view details.
          </div>
        )}
      </div>
    </div>
  );
}
