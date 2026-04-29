/**
 * ASMS Offline Database (IndexedDB via Dexie).
 *
 * This is the local-first datastore for the PWA. When the device is offline,
 * all attendance records are written here. When connectivity is restored,
 * the Background Sync API flushes the queue to the server.
 *
 * ## Schema
 *
 * ### attendanceQueue
 * - `id`: auto-increment primary key
 * - `studentId`: UUID of the student
 * - `studentName`: display name (cached for offline viewing)
 * - `className`: student's class (cached)
 * - `section`: student's section (cached)
 * - `date`: ISO date string (YYYY-MM-DD)
 * - `status`: 'Present' | 'Absent' | 'Late' | 'Leave'
 * - `clientTimestamp`: ISO datetime when the record was created locally
 * - `synced`: boolean — false until successfully POSTed to /v1/attendance/sync
 *
 * ### students
 * - `id`: UUID (same as server)
 * - `studentId`: school-specific identifier
 * - `fullName`: display name
 * - `className`: class
 * - `section`: section
 * - `parentUserId`: FK to parent
 * - `lastSyncedAt`: when this student record was last refreshed from server
 */

import Dexie, { type Table } from 'dexie';

export interface AttendanceQueueItem {
  id?: number;
  studentId: string;
  studentName: string;
  className: string;
  section: string;
  date: string;
  status: 'Present' | 'Absent' | 'Late' | 'Leave';
  clientTimestamp: string;
  synced: boolean;
}

export interface StudentRecord {
  id: string;
  studentId: string;
  fullName: string;
  className: string;
  section: string;
  parentUserId: string;
  lastSyncedAt: string | null;
}

export class ASMSOfflineDB extends Dexie {
  attendanceQueue!: Table<AttendanceQueueItem, number>;
  students!: Table<StudentRecord, string>;

  constructor() {
    super('asms-offline-db');
    this.version(1).stores({
      attendanceQueue: '++id, studentId, date, synced, clientTimestamp',
      students: 'id, studentId, className, section',
    });
  }
}

export const db = new ASMSOfflineDB();

// ── Convenience Helpers ────────────────────────────────────────────────

/**
 * Queue an attendance record for later sync.
 */
export async function queueAttendance(
  studentId: string,
  studentName: string,
  className: string,
  section: string,
  date: string,
  status: 'Present' | 'Absent' | 'Late' | 'Leave',
): Promise<number> {
  return db.attendanceQueue.add({
    studentId,
    studentName,
    className,
    section,
    date,
    status,
    clientTimestamp: new Date().toISOString(),
    synced: false,
  });
}

/**
 * Get all unsynced attendance records.
 */
export async function getUnsyncedRecords(): Promise<AttendanceQueueItem[]> {
  return db.attendanceQueue.where('synced').equals(0).toArray();
}

/**
 * Mark queued records as synced (after successful server response).
 */
export async function markSynced(ids: number[]): Promise<void> {
  await db.attendanceQueue.bulkUpdate(
    ids.map((id) => ({ key: id, changes: { synced: true } })),
  );
}

/**
 * Clean up synced records older than 7 days to save storage.
 */
export async function cleanupSyncedRecords(): Promise<void> {
  const sevenDaysAgo = new Date();
  sevenDaysAgo.setDate(sevenDaysAgo.getDate() - 7);
  const cutoff = sevenDaysAgo.toISOString();

  const synced = await db.attendanceQueue
    .where('synced')
    .equals(1)
    .and((r) => r.clientTimestamp < cutoff)
    .toArray();

  if (synced.length > 0) {
    await db.attendanceQueue.bulkDelete(synced.map((r) => r.id!));
  }
}

/**
 * Upsert a batch of students into the local store.
 */
export async function upsertStudents(students: StudentRecord[]): Promise<void> {
  await db.students.bulkPut(students);
}

/**
 * Get students for a specific class/section, sorted by name.
 */
export async function getStudentsByClass(
  className: string,
  section: string,
): Promise<StudentRecord[]> {
  return db.students
    .where({ className, section })
    .sortBy('fullName');
}

/**
 * Get today's attendance status for a student from the local queue.
 */
export async function getTodayStatus(
  studentId: string,
  date: string,
): Promise<AttendanceQueueItem | undefined> {
  const records = await db.attendanceQueue
    .where({ studentId, date })
    .toArray();
  // Return the most recent entry (highest clientTimestamp)
  return records.sort((a, b) => b.clientTimestamp.localeCompare(a.clientTimestamp))[0];
}
