/**
 * ASMS API Client.
 *
 * Centralized HTTP client that:
 * - Attaches JWT token from localStorage to every request
 * - Includes X-Tenant-ID header for multi-tenant isolation
 * - Handles 401 → auto-logout and redirect to login
 * - Base URL configurable via NEXT_PUBLIC_API_URL
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface ApiOptions extends RequestInit {
  requireAuth?: boolean;
  tenantId?: string;
}

/**
 * Get stored auth tokens from localStorage.
 */
function getTokens(): { accessToken: string | null; tenantId: string | null } {
  if (typeof window === 'undefined') {
    return { accessToken: null, tenantId: null };
  }
  return {
    accessToken: localStorage.getItem('asms_access_token'),
    tenantId: localStorage.getItem('asms_tenant_id'),
  };
}

/**
 * Generic API request handler.
 */
export async function api<T>(
  path: string,
  options: ApiOptions = {},
): Promise<T> {
  const { requireAuth = true, tenantId: overrideTenant, headers, ...rest } = options;

  const { accessToken, tenantId } = getTokens();
  const activeTenant = overrideTenant || tenantId;

  const requestHeaders: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(headers as Record<string, string>),
  };

  if (requireAuth && accessToken) {
    requestHeaders['Authorization'] = `Bearer ${accessToken}`;
  }

  if (activeTenant) {
    requestHeaders['X-Tenant-ID'] = activeTenant;
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...rest,
    headers: requestHeaders,
  });

  // 401 → token expired, clear session and redirect
  if (response.status === 401) {
    clearSession();
    if (typeof window !== 'undefined') {
      window.location.href = '/login';
    }
    throw new Error('Unauthorized');
  }

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(error.detail || 'Request failed');
  }

  // Handle 204 No Content
  if (response.status === 204) {
    return undefined as T;
  }

  return response.json() as Promise<T>;
}

/**
 * Login API call.
 */
export async function loginApi(
  email: string,
  password: string,
  tenantId: string,
): Promise<{ access_token: string; refresh_token: string; role: string }> {
  const response = await fetch(`${API_BASE}/v1/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password, tenant_id: tenantId }),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(error.detail || 'Login failed');
  }

  return response.json();
}

/**
 * Clear all session data from localStorage.
 */
export function clearSession(): void {
  if (typeof window === 'undefined') return;
  localStorage.removeItem('asms_access_token');
  localStorage.removeItem('asms_refresh_token');
  localStorage.removeItem('asms_tenant_id');
  localStorage.removeItem('asms_role');
  localStorage.removeItem('asms_user_id');
}

/**
 * Persist session data to localStorage.
 */
export function setSession(data: {
  access_token: string;
  refresh_token: string;
  tenant_id: string;
  role: string;
  user_id: string;
}): void {
  if (typeof window === 'undefined') return;
  localStorage.setItem('asms_access_token', data.access_token);
  localStorage.setItem('asms_refresh_token', data.refresh_token);
  localStorage.setItem('asms_tenant_id', data.tenant_id);
  localStorage.setItem('asms_role', data.role);
  localStorage.setItem('asms_user_id', data.user_id);
}

/**
 * Check if user is currently authenticated.
 */
export function isAuthenticated(): boolean {
  if (typeof window === 'undefined') return false;
  return !!localStorage.getItem('asms_access_token');
}

// ── Finance API ────────────────────────────────────────────────────

export interface Transaction {
  id: string;
  tenant_id: string;
  user_id: string;
  amount: number;
  type: 'FeeCollection' | 'SalaryPayment' | 'Expense';
  status: 'QueuedForApproval' | 'Completed' | 'Rejected';
  approval_status: 'PendingApproval' | 'Approved' | 'Rejected';
  reason: string | null;
  created_at: string;
  updated_at: string;
  approved_by: string | null;
}

export async function fetchTransactions(params?: {
  approvalStatus?: 'PendingApproval' | 'Approved' | 'Rejected';
  type?: 'FeeCollection' | 'SalaryPayment' | 'Expense';
  limit?: number;
  offset?: number;
}): Promise<Transaction[]> {
  const search = new URLSearchParams();
  if (params?.approvalStatus) search.set('approval_status', params.approvalStatus);
  if (params?.type) search.set('type', params.type);
  if (params?.limit) search.set('limit', String(params.limit));
  if (params?.offset) search.set('offset', String(params.offset));

  const query = search.toString() ? `?${search.toString()}` : '';
  return api<Transaction[]>(`/v1/finance/transactions${query}`);
}

export async function approveTransaction(id: string): Promise<{ status: string; executed_at: string }> {
  return api<{ status: string; executed_at: string }>(`/v1/finance/transactions/${id}/approve`, {
    method: 'PATCH',
  });
}

export async function rejectTransaction(id: string): Promise<{ status: string; rejected_at: string }> {
  return api<{ status: string; rejected_at: string }>(`/v1/finance/transactions/${id}/reject`, {
    method: 'PATCH',
  });
}

// ── Student Schemas ──────────────────────────────────────────────────

export interface AcademicRecord {
  gpa?: number;
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  [key: string]: any; // Allow extra fields
}

export interface MedicalInfo {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  [key: string]: any; // Allow extra fields
}

export interface DisciplinaryInfo {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  [key: string]: any; // Allow extra fields
}

export interface StudentListItem {
  id: string;
  student_id: string;
  full_name: string;
  class_name: string;
  section: string;
  gpa?: number;
}

export interface StudentDetailRead {
  id: string;
  student_id: string;
  full_name: string;
  class_name: string;
  section: string;
  parent_name?: string;
  academic_record: AcademicRecord;
  medical_info: MedicalInfo;
  disciplinary_info: DisciplinaryInfo;
  created_at: string;
  updated_at: string;
}

export type PreferredLanguage = 'en' | 'ur';

// ── Academics Schemas ────────────────────────────────────────────────


export interface ClassSectionRead {
  id: string;
  tenant_id: string;
  class_name: string;
  section: string;
  teacher_id?: string;
  academic_year: string;
  description?: string;
  created_at: string;
  updated_at: string;
}

export interface ClassSectionTeacherRead extends ClassSectionRead {
  teacher_full_name?: string;
}

// ── Academics API ────────────────────────────────────────────────────

export async function fetchClasses(params?: {
  limit?: number;
  offset?: number;
}): Promise<ClassSectionTeacherRead[]> {
  const search = new URLSearchParams();
  if (params?.limit) search.set('limit', String(params.limit));
  if (params?.offset) search.set('offset', String(params.offset));

  const query = search.toString() ? `?${search.toString()}` : '';
  return api<ClassSectionTeacherRead[]>(`/v1/academics/classes${query}`);
}

// ── Student API ──────────────────────────────────────────────────────

export async function fetchStudents(params?: {
  search_query?: string;
  limit?: number;
  offset?: number;
}): Promise<StudentListItem[]> {
  const search = new URLSearchParams();
  if (params?.search_query) search.set('search_query', params.search_query);
  if (params?.limit) search.set('limit', String(params.limit));
  if (params?.offset) search.set('offset', String(params.offset));

  const query = search.toString() ? `?${search.toString()}` : '';
  return api<StudentListItem[]>(`/v1/students${query}`);
}

export async function fetchStudentById(id: string): Promise<StudentDetailRead> {
  return api<StudentDetailRead>(`/v1/students/${id}`);
}

// ── Attendance API ───────────────────────────────────────────────────

export interface AttendanceRecord {
  id: string;
  tenant_id: string;
  student_id: string;
  date: string;
  status: 'Present' | 'Absent' | 'Late' | 'Leave';
  recorded_by: string;
  is_synced: boolean;
  client_timestamp: string;
  created_at: string;
}

export interface AttendanceSyncResponse {
  synced: number;
  conflicts: { student_id: string; resolution: string }[];
}

/**
 * Fetch attendance records with optional filters.
 */
export async function fetchAttendance(params?: {
  date?: string;
  class_name?: string;
  student_id?: string;
  limit?: number;
  offset?: number;
}): Promise<AttendanceRecord[]> {
  const search = new URLSearchParams();
  if (params?.date) search.set('date', params.date);
  if (params?.class_name) search.set('class_name', params.class_name);
  if (params?.student_id) search.set('student_id', params.student_id);
  if (params?.limit) search.set('limit', String(params.limit));
  if (params?.offset) search.set('offset', String(params.offset));

  const query = search.toString() ? `?${search.toString()}` : '';
  return api<AttendanceRecord[]>(`/v1/attendance${query}`);
}

/**
 * Record attendance for a single student.
 */
export async function createAttendance(params: {
  student_id: string;
  date: string;
  status: 'Present' | 'Absent' | 'Late' | 'Leave';
}): Promise<AttendanceRecord> {
  const search = new URLSearchParams({
    student_id: params.student_id,
    date: params.date,
    status_attendance: params.status,
  });
  return api<AttendanceRecord>(`/v1/attendance?${search.toString()}`, {
    method: 'POST',
  });
}

/**
 * Batch sync offline attendance records.
 */
export async function syncAttendance(
  records: {
    student_id: string;
    date: string;
    status: 'Present' | 'Absent' | 'Late' | 'Leave';
    client_timestamp: string;
  }[],
): Promise<AttendanceSyncResponse> {
  return api<AttendanceSyncResponse>('/v1/attendance/sync', {
    method: 'POST',
    body: JSON.stringify({ records }),
  });
}
