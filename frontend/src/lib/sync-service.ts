/**
 * Background Sync Service.
 *
 * Bridges the IndexedDB attendance queue with the backend `/v1/attendance/sync` API.
 *
 * ## Flow
 *
 * 1. Browser detects connectivity restored (online event or Background Sync)
 * 2. `flushQueue()` reads all unsynced records from Dexie
 * 3. POSTs them to the backend sync endpoint
 * 4. On success: marks records as synced, runs cleanup
 * 5. On failure: leaves records in queue for next retry
 *
 * ## Triggers
 *
 * - **Manual**: `flushQueue()` called by UI when user clicks "Sync Now"
 * - **Automatic**: Background Sync event from service worker (`sync` tag: 'sync-attendance')
 * - **Connectivity**: Window `online` event listener
 */

import { api } from './api';
import {
  db,
  getUnsyncedRecords,
  markSynced,
  cleanupSyncedRecords,
} from './offline-db';

export interface SyncResult {
  synced: number;
  conflicts: { student_id: string; resolution: string }[];
}

/**
 * Flush all unsynced attendance records to the server.
 *
 * Called by:
 * - Service Worker background sync handler
 * - Window 'online' event listener
 * - Manual "Sync Now" button in UI
 */
export async function flushQueue(): Promise<SyncResult> {
  const records = await getUnsyncedRecords();

  if (records.length === 0) {
    return { synced: 0, conflicts: [] };
  }

  // Transform to API payload format
  const payload = {
    records: records.map((r) => ({
      student_id: r.studentId,
      date: r.date,
      status: r.status,
      client_timestamp: r.clientTimestamp,
    })),
  };

  try {
    const result = await api<SyncResult>('/v1/attendance/sync', {
      method: 'POST',
      body: JSON.stringify(payload),
    });

    // Mark synced records
    const syncedIds = records.map((r) => r.id!).slice(0, result.synced);
    await markSynced(syncedIds);

    // Cleanup old synced records
    await cleanupSyncedRecords();

    return result;
  } catch (error) {
    // Leave records in queue for next retry
    console.warn('[Sync] Queue flush failed — records remain queued:', error);
    throw error;
  }
}

/**
 * Register Background Sync handler.
 *
 * Called from the browser context (not service worker) because
 * next-pwa's workbox runtime caching handles the sync event.
 */
export function registerBackgroundSync(): void {
  if (typeof window === 'undefined') return;

  // Method 1: Service Worker Background Sync API
  if ('serviceWorker' in navigator && 'SyncManager' in window) {
    navigator.serviceWorker.ready.then((registration) => {
      const swReg = registration as ServiceWorkerRegistration & {
        sync: { register: (tag: string) => Promise<void> };
      };
      swReg.sync.register('sync-attendance').catch(() => {
        // Fallback: Background Sync not supported, use online event
        console.log('[Sync] Background Sync API unavailable — using online fallback');
      });
    });
  }

  // Method 2: Window online event (fallback)
  window.addEventListener('online', () => {
    console.log('[Sync] Device came online — flushing queue');
    flushQueue().catch(() => {
      // Silently fail — will retry on next online event
    });
  });
}

/**
 * Get sync status for the UI indicator.
 */
export async function getSyncStatus(): Promise<{
  pending: number;
  isOnline: boolean;
}> {
  const pending = await db.attendanceQueue.where('synced').equals(0).count();
  return {
    pending,
    isOnline: typeof navigator !== 'undefined' ? navigator.onLine : true,
  };
}
