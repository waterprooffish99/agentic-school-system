import { AttendanceMarker } from '@/components/attendance/AttendanceMarker';
import DashboardLayout from '@/components/dashboard/DashboardLayout';

/**
 * Teacher Attendance page.
 * /en/dashboard/teacher/attendance
 * /ur/dashboard/teacher/attendance
 */
export default function AttendancePage() {
  return (
    <DashboardLayout>
      <AttendanceMarker />
    </DashboardLayout>
  );
}
