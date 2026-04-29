"""
Attendance Sync Service — Last-Writer-Wins Conflict Resolution.

This service handles the reconciliation of offline-recorded attendance
data with the server database. It implements the Last-Writer-Wins (LWW)
strategy for conflict resolution:

1. Each offline record carries a `client_timestamp` from the device.
2. If no server record exists for (student_id, date) → INSERT.
3. If a server record exists:
   - If `client_timestamp` > `server.client_timestamp` → UPDATE (client-wins)
   - If `client_timestamp` <= `server.client_timestamp` → SKIP (server-wins)

This approach is deterministic, idempotent, and requires no coordination
between clients — making it ideal for the ASMS offline-first PWA.
"""

from datetime import date, datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import AttendanceRecord, Student


class SyncItem(BaseModel):
    """A single attendance record from an offline client."""

    student_id: UUID
    date: date
    status: str  # "Present", "Absent", "Late", "Leave"
    client_timestamp: datetime


class SyncResult(BaseModel):
    """Outcome of processing a single sync item."""

    student_id: UUID
    action: str  # "inserted", "updated", "server-wins", "skipped"
    detail: Optional[str] = None


class AttendanceSyncService:
    """
    Service for reconciling offline attendance records.

    Usage:
        service = AttendanceSyncService(db, tenant_id, recorded_by)
        result = await service.sync_records([SyncItem(...), ...])
    """

    def __init__(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        recorded_by: UUID,
    ):
        self.db = db
        self.tenant_id = tenant_id
        self.recorded_by = recorded_by

    async def sync_records(self, items: list[SyncItem]) -> list[SyncResult]:
        """
        Process a batch of offline attendance records.

        Returns a list of results, one per input item, indicating
        whether each was inserted, updated, or conflicted.
        """
        results: list[SyncResult] = []

        for item in items:
            result = await self._process_single(item)
            results.append(result)

        await self.db.flush()
        return results

    async def _process_single(self, item: SyncItem) -> SyncResult:
        """
        Reconcile a single offline attendance record.

        Steps:
        1. Verify student exists in this tenant
        2. Look up existing record for (student_id, date)
        3. Apply INSERT / UPDATE / conflict resolution
        """
        # Step 1: Verify tenant-scoped student
        student = await self._verify_student(item.student_id)
        if not student:
            return SyncResult(
                student_id=item.student_id,
                action="skipped",
                detail="Student not found in tenant",
            )

        # Step 2: Look up existing record
        existing = await self._find_existing(item.student_id, item.date)

        # Step 3: Resolve
        if existing is None:
            return await self._insert(item)
        elif existing.client_timestamp < item.client_timestamp:
            return await self._update(existing, item)
        else:
            return SyncResult(
                student_id=item.student_id,
                action="server-wins",
                detail="Existing record is newer or same timestamp",
            )

    async def _verify_student(self, student_id: UUID) -> Optional[Student]:
        """Check that the student exists in the current tenant."""
        stmt = select(Student).where(
            and_(
                Student.id == student_id,
                Student.tenant_id == self.tenant_id,
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def _find_existing(
        self, student_id: UUID, date: date
    ) -> Optional[AttendanceRecord]:
        """Find an existing attendance record for this student+date."""
        stmt = select(AttendanceRecord).where(
            and_(
                AttendanceRecord.student_id == student_id,
                AttendanceRecord.date == date,
                AttendanceRecord.tenant_id == self.tenant_id,
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def _insert(self, item: SyncItem) -> SyncResult:
        """Insert a new attendance record."""
        record = AttendanceRecord(
            tenant_id=self.tenant_id,
            student_id=item.student_id,
            date=item.date,
            status=item.status,
            recorded_by=self.recorded_by,
            is_synced=False,  # Client-originated
            client_timestamp=item.client_timestamp,
        )
        self.db.add(record)
        return SyncResult(student_id=item.student_id, action="inserted")

    async def _update(
        self, existing: AttendanceRecord, item: SyncItem
    ) -> SyncResult:
        """Update existing record with newer client data (client-wins)."""
        existing.status = item.status
        existing.recorded_by = self.recorded_by
        existing.is_synced = False
        existing.client_timestamp = item.client_timestamp
        return SyncResult(
            student_id=item.student_id,
            action="updated",
            detail="client-wins (newer timestamp)",
        )
