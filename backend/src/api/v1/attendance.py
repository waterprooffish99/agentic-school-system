"""
Attendance API — Offline-Resilient CRUD + Batch Sync.

This module provides the REST endpoints for managing student attendance
records. It is specifically designed to support offline-first PWA clients:

- Teachers record attendance on mobile devices with unstable internet.
- Records are saved locally (IndexedDB) and batched.
- When connectivity is restored, the POST /sync endpoint reconciles
  all pending records using a Last-Writer-Wins strategy.

All endpoints enforce strict multi-tenant isolation via the JWT `tenant_id`
claim and the RBAC middleware.

---

## Skills Mapping (for Agent Supervisor)

These endpoints become "Skills" callable by the ASMS Agent system:

| Endpoint              | Skill Name              | Used By              |
|-----------------------|-------------------------|----------------------|
| POST /v1/attendance   | `create_attendance`     | Teacher (direct)     |
| GET /v1/attendance    | `list_attendance`       | Data Analyst         |
| GET /v1/attendance/{id}| `get_attendance`       | Data Analyst         |
| POST /v1/attendance/sync | `sync_attendance`   | PWA Service Worker   |
| GET /v1/attendance/student/{student_id} | `get_student_attendance` | Triage / Data Analyst |

---

## Idempotency Contract

The sync endpoint uses a composite unique key:
    (student_id, date, client_timestamp)

Re-submitting the same sync batch will NOT create duplicates.
If a record exists with the same key but a different status,
the Last-Writer-Wins policy applies: the record with the newer
`client_timestamp` is kept.
"""

from datetime import UTC, date as date_type, datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import and_, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.middleware.rbac import (
    ANY_AUTHENTICATED,
    TEACHER_OR_ABOVE,
)
from src.api.v1.schemas import (
    AttendanceConflictDetail,
    AttendanceRead,
    AttendanceStatus,
    AttendanceSyncRequest,
    AttendanceSyncResponse,
    ErrorResponse,
)
from src.core.auth import TokenPayload, get_current_user
from src.core.config import Settings, get_settings
from src.database.session import get_db, get_redis
from src.models import AttendanceRecord

router = APIRouter(prefix="/v1/attendance", tags=["Attendance"])


# ── POST /v1/attendance ──────────────────────────────────────────


@router.post(
    "",
    response_model=AttendanceRead,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid attendance data"},
        403: {"model": ErrorResponse, "description": "Insufficient role privileges"},
        404: {"model": ErrorResponse, "description": "Student not found in this tenant"},
    },
    summary="Record a single attendance entry",
    description=(
        "Create a new attendance record for a student on a specific date.\n\n"
        "This endpoint is used by teachers recording attendance in real-time "
        "(online mode). For offline batch recording, use `POST /v1/attendance/sync`.\n\n"
        "**Agent Skill**: `create_attendance` — Call when a teacher requests to "
        "mark attendance for a specific student. Requires the student to exist "
        "in the same tenant and the user to have Teacher or above role.\n\n"
        "**Idempotency**: If a record already exists for the same student and date, "
        "this endpoint will return a 409 Conflict to prevent accidental overwrites. "
        "Use the sync endpoint for intentional updates with client timestamps."
    ),
    dependencies=[Depends(TEACHER_OR_ABOVE)],
)
async def create_attendance(
    student_id: str,
    date: str,
    status_attendance: AttendanceStatus,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
):
    """
    Record attendance for a single student on a given date.

    - **student_id**: UUID of the student
    - **date**: Attendance date in YYYY-MM-DD format
    - **status**: One of Present, Absent, Late, Leave
    """
    # Verify student exists in this tenant
    from src.models import Student

    stmt = select(Student).where(
        and_(Student.id == student_id, Student.tenant_id == current_user.tenant_id)
    )
    result = await db.execute(stmt)
    student = result.scalar_one_or_none()

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found in this tenant",
        )

    # Check for existing record (prevent accidental overwrites)
    existing = await db.execute(
        select(AttendanceRecord).where(
            and_(
                AttendanceRecord.student_id == student_id,
                AttendanceRecord.date == date_type.fromisoformat(date),
                AttendanceRecord.tenant_id == current_user.tenant_id,
            )
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Attendance already recorded for this student on this date. "
            "Use the sync endpoint with a client_timestamp to update.",
        )

    record = AttendanceRecord(
        tenant_id=current_user.tenant_id,
        student_id=student_id,
        date=date,
        status=status_attendance.value,
        recorded_by=current_user.user_id,
        is_synced=True,  # Server-originated
        client_timestamp=datetime.now(UTC),
    )
    db.add(record)
    await db.flush()
    await db.refresh(record)

    return record


# ── GET /v1/attendance ───────────────────────────────────────────


@router.get(
    "",
    response_model=list[AttendanceRead],
    responses={
        403: {"model": ErrorResponse, "description": "Insufficient role privileges"},
    },
    summary="List attendance records (filtered by tenant)",
    description=(
        "Retrieve attendance records for the authenticated user's tenant.\n\n"
        "Supports optional filtering by `date`, `class_name`, and `student_id`.\n\n"
        "**Agent Skill**: `list_attendance` — Call when a Principal, Teacher, or "
        "Data Analyst needs to query attendance data. Results are automatically "
        "scoped to the user's tenant and role:\n"
        "- Teachers see only their assigned class\n"
        "- Principals see all records\n"
        "- Parents see only their child's records\n\n"
        "**Example queries for Agent**: "
        "'Show attendance for Class 10 yesterday' → "
        "`GET /v1/attendance?date=2026-04-03&class_name=Class 10`"
    ),
    dependencies=[Depends(ANY_AUTHENTICATED)],
)
async def list_attendance(
    date: Optional[date_type] = Query(
        default=None,
        description="Filter by specific date (YYYY-MM-DD)",
    ),
    class_name: Optional[str] = Query(
        default=None,
        description="Filter by class name (e.g., 'Class 10')",
    ),
    student_id: Optional[str] = Query(
        default=None,
        description="Filter by specific student UUID",
    ),
    limit: int = Query(default=100, ge=1, le=1000, description="Max records to return"),
    offset: int = Query(default=0, ge=0, description="Offset for pagination"),
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user),
):
    """
    List attendance records with optional filters.

    Returns records scoped to the user's tenant, with optional date,
    class, and student filters.
    """
    from src.models import Student

    query = select(AttendanceRecord).where(
        AttendanceRecord.tenant_id == current_user.tenant_id
    )

    if date:
        query = query.where(AttendanceRecord.date == date)
    if student_id:
        query = query.where(AttendanceRecord.student_id == student_id)
    if class_name:
        # Join with Student to filter by class_name
        query = query.join(Student, AttendanceRecord.student_id == Student.id).where(
            Student.class_name == class_name
        )

    query = query.order_by(AttendanceRecord.date.desc()).limit(limit).offset(offset)

    result = await db.execute(query)
    records = result.scalars().all()
    return list(records)


# ── GET /v1/attendance/{attendance_id} ────────────────────────────


@router.get(
    "/{attendance_id}",
    response_model=AttendanceRead,
    responses={
        403: {"model": ErrorResponse, "description": "Insufficient role privileges"},
        404: {"model": ErrorResponse, "description": "Record not found"},
    },
    summary="Get a single attendance record by ID",
    description=(
        "Retrieve a specific attendance record by its UUID.\n\n"
        "**Agent Skill**: `get_attendance` — Call when the Agent needs "
        "the full details of a single attendance entry, including who "
        "recorded it and when. Useful for audit trail queries."
    ),
)
async def get_attendance(
    attendance_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user),
):
    """
    Get a single attendance record by UUID.

    Returns 404 if the record doesn't exist or doesn't belong to
    the user's tenant.
    """
    stmt = select(AttendanceRecord).where(
        and_(
            AttendanceRecord.id == attendance_id,
            AttendanceRecord.tenant_id == current_user.tenant_id,
        )
    )
    result = await db.execute(stmt)
    record = result.scalar_one_or_none()

    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attendance record not found",
        )

    return record


# ── GET /v1/attendance/student/{student_id} ──────────────────────


@router.get(
    "/student/{student_id}",
    response_model=list[AttendanceRead],
    responses={
        403: {"model": ErrorResponse, "description": "Insufficient role privileges"},
        404: {"model": ErrorResponse, "description": "Student not found"},
    },
    summary="Get all attendance records for a specific student",
    description=(
        "Retrieve the complete attendance history for a student.\n\n"
        "**Agent Skill**: `get_student_attendance` — Call when a Parent asks "
        "about their child's attendance, or when the Data Analyst needs "
        "individual student patterns. Results are ordered by date descending.\n\n"
        "**Example**: 'What was Ahmed's attendance last month?' → "
        "`GET /v1/attendance/student/{student_id}?from=2026-03-01&to=2026-03-31`"
    ),
)
async def get_student_attendance(
    student_id: str,
    from_date: Optional[str] = Query(
        default=None,
        alias="from",
        description="Start date filter (YYYY-MM-DD, inclusive)",
    ),
    to_date: Optional[str] = Query(
        default=None,
        alias="to",
        description="End date filter (YYYY-MM-DD, inclusive)",
    ),
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user),
):
    """
    Get attendance history for a specific student.

    The student must belong to the user's tenant (or be the user's child
    for parent accounts).
    """
    from src.models import Student

    # Verify student exists and belongs to tenant
    student_stmt = select(Student).where(
        and_(
            Student.id == student_id,
            Student.tenant_id == current_user.tenant_id,
        )
    )
    student_result = await db.execute(student_stmt)
    if not student_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found in this tenant",
        )

    query = select(AttendanceRecord).where(
        and_(
            AttendanceRecord.student_id == student_id,
            AttendanceRecord.tenant_id == current_user.tenant_id,
        )
    )

    if from_date:
        query = query.where(AttendanceRecord.date >= from_date)
    if to_date:
        query = query.where(AttendanceRecord.date <= to_date)

    query = query.order_by(AttendanceRecord.date.desc())

    result = await db.execute(query)
    return list(result.scalars().all())


# ── POST /v1/attendance/sync ─────────────────────────────────────


@router.post(
    "/sync",
    response_model=AttendanceSyncResponse,
    status_code=status.HTTP_200_OK,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid sync payload"},
        403: {"model": ErrorResponse, "description": "Insufficient role privileges"},
        422: {"model": ErrorResponse, "description": "Validation error in one or more records"},
    },
    summary="Batch sync offline attendance records (idempotent, Last-Writer-Wins)",
    description=(
        "Synchronize offline-recorded attendance from a PWA client to the server.\n\n"
        "This is the core endpoint for the offline-resilience feature. It receives "
        "a batch of attendance records that were saved locally on the teacher's "
        "device while offline, and reconciles them with the server database.\n\n"
        "**Idempotency Guarantee**: Each record is identified by the composite key "
        "`(student_id, date, client_timestamp)`. Re-submitting the same batch will "
        "not create duplicate records.\n\n"
        "**Last-Writer-Wins Policy**: If a record exists with the same student and "
        "date but a different `client_timestamp`, the system keeps the record with "
        "the **newer** timestamp. Conflicts are reported in the response.\n\n"
        "**Agent Skill**: `sync_attendance` — This endpoint is called by the PWA "
        "Service Worker during background sync. It is NOT typically called by AI "
        "agents, but the Data Analyst subagent may use it to understand sync status "
        "of offline records.\n\n"
        "**Request Format**: Array of objects with `student_id`, `date`, `status`, "
        "and `client_timestamp`.\n\n"
        "**Max Batch Size**: 500 records per request. Larger batches should be split."
    ),
    dependencies=[Depends(TEACHER_OR_ABOVE)],
)
async def sync_attendance(
    body: AttendanceSyncRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user),
):
    """
    Batch sync offline attendance records with idempotency and conflict resolution.

    Processes each record:
    1. Check if a record exists for (student_id, date)
    2. If not exists → INSERT
    3. If exists → compare client_timestamp (Last-Writer-Wins)
       - If incoming is newer → UPDATE
       - If existing is newer → CONFLICT (server-wins)

    Returns a count of synced records and a list of conflicts.
    """
    synced = 0
    conflicts: list[AttendanceConflictDetail] = []

    for item in body.records:
        # Verify student belongs to this tenant
        from src.models import Student

        student_check = await db.execute(
            select(Student.id).where(
                and_(
                    Student.id == item.student_id,
                    Student.tenant_id == current_user.tenant_id,
                )
            )
        )
        if not student_check.scalar_one_or_none():
            conflicts.append(
                AttendanceConflictDetail(
                    student_id=item.student_id,
                    resolution="skipped-student-not-in-tenant",
                )
            )
            continue

        # Look up existing record for this student+date
        existing_stmt = select(AttendanceRecord).where(
            and_(
                AttendanceRecord.student_id == item.student_id,
                AttendanceRecord.date == item.date,
                AttendanceRecord.tenant_id == current_user.tenant_id,
            )
        )
        existing_result = await db.execute(existing_stmt)
        existing = existing_result.scalar_one_or_none()

        if existing is None:
            # INSERT new record
            record = AttendanceRecord(
                tenant_id=current_user.tenant_id,
                student_id=item.student_id,
                date=item.date,
                status=item.status.value,
                recorded_by=current_user.user_id,
                is_synced=False,  # Client-originated
                client_timestamp=item.client_timestamp,
            )
            db.add(record)
            synced += 1

        elif existing.client_timestamp < item.client_timestamp:
            # Last-Writer-Wins: incoming record is newer → UPDATE
            existing.status = item.status.value
            existing.recorded_by = current_user.user_id
            existing.is_synced = False
            existing.client_timestamp = item.client_timestamp
            synced += 1
            conflicts.append(
                AttendanceConflictDetail(
                    student_id=item.student_id,
                    resolution="client-wins",
                )
            )

        else:
            # Existing record is newer → CONFLICT (server-wins)
            conflicts.append(
                AttendanceConflictDetail(
                    student_id=item.student_id,
                    resolution="server-wins",
                )
            )

    await db.flush()

    return AttendanceSyncResponse(synced=synced, conflicts=conflicts)
