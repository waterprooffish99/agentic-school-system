"""
ASMS Pydantic Schemas for Request/Response Validation.

All schemas are strictly typed, exclude sensitive fields, and
enforce multi-tenant input validation.
"""

from datetime import date, datetime
from enum import Enum
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ── Enum Schemas ──────────────────────────────────────────────────


class UserRole(str, Enum):
    SUPER_ADMIN = "SuperAdmin"
    PRINCIPAL = "Principal"
    TEACHER = "Teacher"
    ACCOUNTANT = "Accountant"
    PARENT = "Parent"
    STUDENT = "Student"


class AttendanceStatus(str, Enum):
    PRESENT = "Present"
    ABSENT = "Absent"
    LATE = "Late"
    LEAVE = "Leave"


class PreferredLanguage(str, Enum):
    EN = "en"
    UR = "ur"


class TransactionType(str, Enum):
    FEE_COLLECTION = "FeeCollection"
    SALARY_PAYMENT = "SalaryPayment"
    EXPENSE = "Expense"


class TransactionStatus(str, Enum):
    PENDING = "Pending"
    COMPLETED = "Completed"
    REJECTED = "Rejected"
    QUEUED_FOR_APPROVAL = "QueuedForApproval"


class ApprovalStatus(str, Enum):
    APPROVED = "Approved"
    REJECTED = "Rejected"
    PENDING_APPROVAL = "PendingApproval"


# ── Base Schemas ──────────────────────────────────────────────────


class TimestampMixin(BaseModel):
    created_at: datetime
    updated_at: datetime


# ── Tenant Schemas ────────────────────────────────────────────────


class TenantCreate(BaseModel):
    """Schema for creating a new school tenant."""

    name: str = Field(..., min_length=1, max_length=255, description="Official name of the school")
    domain: str = Field(
        ...,
        min_length=1,
        max_length=255,
        pattern=r"^[a-zA-Z0-9]([a-zA-Z0-9\-]*[a-zA-Z0-9])?$",
        description="Unique domain slug for tenant isolation (e.g., 'school-alpha')",
    )
    config: dict = Field(
        default_factory=dict,
        description="JSONB settings: bilingual flags, feature toggles, timezone",
    )


class TenantRead(TimestampMixin):
    id: UUID
    name: str
    domain: str
    config: dict

    model_config = ConfigDict(from_attributes=True)


# ── User Schemas ──────────────────────────────────────────────────


class UserCreate(BaseModel):
    """Schema for creating a new user account (staff/parent)."""

    email: EmailStr = Field(..., description="User email address (unique per tenant)")
    password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="Plain-text password (hashed server-side before storage)",
    )
    role: UserRole = Field(..., description="RBAC role determining API access permissions")
    full_name: str = Field(..., min_length=1, max_length=255, description="Display name")
    preferred_language: PreferredLanguage = Field(
        default=PreferredLanguage.EN,
        description="UI language preference: 'en' for English, 'ur' for Urdu",
    )


class UserRead(TimestampMixin):
    id: UUID
    tenant_id: UUID
    email: str
    role: UserRole
    full_name: str
    preferred_language: PreferredLanguage

    model_config = ConfigDict(from_attributes=True)


class UserUpdate(BaseModel):
    """Partial update schema — only provided fields are modified."""

    full_name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    preferred_language: Optional[PreferredLanguage] = None


# ── Student Schemas ───────────────────────────────────────────────


class StudentCreate(BaseModel):
    """Schema for enrolling a new student into a class/section."""

    student_id: str = Field(
        ...,
        min_length=1,
        max_length=64,
        description="School-specific student identifier (e.g., 'STU-2025-001')",
    )
    full_name: str = Field(..., min_length=1, max_length=255, description="Student's full legal name")
    class_name: str = Field(
        ...,
        min_length=1,
        max_length=64,
        description="Grade/class name (e.g., 'Class 10', 'KG-A')",
    )
    section: str = Field(default="A", min_length=1, max_length=16, description="Section label")
    parent_user_id: UUID = Field(
        ...,
        description="UUID of the parent/guardian User account for family portal access",
    )
    academic_record: dict = Field(default_factory=dict, description="JSONB: grades, enrollments, etc.")
    medical_info: dict = Field(default_factory=dict, description="JSONB: allergies, conditions, etc.")
    disciplinary_info: dict = Field(default_factory=dict, description="JSONB: incidents, warnings, etc.")


class StudentRead(TimestampMixin):
    id: UUID
    tenant_id: UUID
    student_id: str
    full_name: str
    class_name: str
    section: str
    parent_user_id: UUID
    academic_record: dict
    medical_info: dict
    disciplinary_info: dict

    model_config = ConfigDict(from_attributes=True)


class StudentUpdate(BaseModel):
    """Partial update for student profile fields."""

    full_name: Optional[str] = None
    class_name: Optional[str] = None
    section: Optional[str] = None
    academic_record: Optional[dict] = None
    medical_info: Optional[dict] = None
    disciplinary_info: Optional[dict] = None


class AcademicRecord(BaseModel):
    gpa: Optional[float] = None
    class Config:
        extra = "allow" # Allow extra fields for flexibility

class MedicalInfo(BaseModel):
    class Config:
        extra = "allow"

class DisciplinaryInfo(BaseModel):
    class Config:
        extra = "allow"

class StudentDetailRead(TimestampMixin):
    id: UUID
    student_id: str = Field(..., description="School-specific identifier")
    full_name: str
    class_name: str
    section: str
    parent_name: Optional[str] = None
    academic_record: AcademicRecord
    medical_info: MedicalInfo
    disciplinary_info: DisciplinaryInfo

    model_config = ConfigDict(from_attributes=True)


# ── Class/Section Schemas ─────────────────────────────────────────


class ClassSectionCreate(BaseModel):
    """Schema for creating a class/section grouping."""

    class_name: str = Field(..., min_length=1, max_length=64, description="Class name (e.g., 'Class 10')")
    section: str = Field(..., min_length=1, max_length=16, description="Section label (e.g., 'A', 'B')")
    teacher_id: Optional[UUID] = Field(default=None, description="UUID of homeroom teacher")
    academic_year: str = Field(
        ...,
        min_length=4,
        max_length=16,
        pattern=r"^\d{4}-\d{4}$",
        description="Academic year range (e.g., '2025-2026')",
    )
    description: Optional[str] = Field(default=None, description="Optional class description")


class ClassSectionRead(TimestampMixin):
    id: UUID
    tenant_id: UUID
    class_name: str
    section: str
    teacher_id: Optional[UUID]
    academic_year: str
    description: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ClassSectionTeacherRead(TimestampMixin): # Explicitly define fields, inherit only from TimestampMixin
    id: UUID
    tenant_id: UUID
    class_name: str
    section: str
    teacher_id: Optional[UUID] # Keep this for direct mapping from ClassSectionModel
    academic_year: str
    description: Optional[str] = None
    teacher_full_name: Optional[str] = None # Added for the teacher's name

    model_config = ConfigDict(from_attributes=True)


# ── Attendance Schemas ────────────────────────────────────────────


class AttendanceSyncItem(BaseModel):
    """
    Single attendance record from offline client.

    Used by the batch sync endpoint to reconcile offline data.
    Idempotency key: (student_id, date, client_timestamp).
    Last-Writer-Wins: newer client_timestamp overwrites existing record.
    """

    student_id: UUID = Field(..., description="UUID of the student")
    attendance_date: date = Field(..., description="Attendance date (YYYY-MM-DD)", alias="date")
    attendance_status: AttendanceStatus = Field(..., description="Attendance status for this date", alias="status")
    client_timestamp: datetime = Field(
        ...,
        description="Client device timestamp (for Last-Writer-Wins conflict resolution)",
    )

    model_config = {"populate_by_name": True}


class AttendanceSyncRequest(BaseModel):
    """
    Batch sync request containing multiple offline attendance records.

    The endpoint processes all records idempotently — re-submitting the
    same batch will not create duplicates.
    """

    records: list[AttendanceSyncItem] = Field(
        ...,
        min_length=1,
        max_length=500,
        description="List of attendance records to sync (max 500 per request)",
    )


class AttendanceConflictDetail(BaseModel):
    student_id: UUID
    resolution: str = Field(
        ...,
        description="How the conflict was resolved: 'client-wins', 'server-wins', or 'inserted'",
    )


class AttendanceSyncResponse(BaseModel):
    """
    Response from the attendance sync endpoint.

    Reports how many records were synced and any conflicts resolved.
    """

    synced: int = Field(..., description="Number of records successfully persisted")
    conflicts: list[AttendanceConflictDetail] = Field(
        default_factory=list,
        description="Details of records that had conflicts and how they were resolved",
    )


class AttendanceRead(TimestampMixin):
    id: UUID
    tenant_id: UUID
    student_id: UUID
    date: date
    status: AttendanceStatus
    recorded_by: UUID
    is_synced: bool
    client_timestamp: datetime

    model_config = ConfigDict(from_attributes=True)


# ── Transaction Schemas ───────────────────────────────────────────


class TransactionCreate(BaseModel):
    """Queue a financial transaction for HITL approval."""

    user_id: UUID = Field(..., description="UUID of the user this transaction relates to")
    amount: float = Field(..., gt=0, description="Transaction amount (must be positive)")
    type: TransactionType = Field(..., description="Type of financial transaction")
    reason: Optional[str] = Field(default=None, description="Optional explanation for the transaction")


class TransactionRead(TimestampMixin):
    id: UUID
    tenant_id: UUID
    user_id: UUID
    amount: float
    type: TransactionType
    status: TransactionStatus
    approval_status: ApprovalStatus
    approved_by: Optional[UUID] = None
    reason: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class TransactionApproveResponse(BaseModel):
    status: str = Field(..., description="Result: 'Approved'")
    executed_at: datetime = Field(..., description="Timestamp of approval execution")


# ── Auth Schemas ──────────────────────────────────────────────────


class LoginRequest(BaseModel):
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=1, description="User password")
    tenant_id: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Tenant identifier — UUID or domain slug (e.g., 'school-alpha-test')",
    )


class LoginResponse(BaseModel):
    access_token: str = Field(..., description="JWT access token for API authentication")
    refresh_token: str = Field(..., description="JWT refresh token for obtaining new access tokens")
    role: UserRole = Field(..., description="User's RBAC role (from token claims)")


# ── Generic Response ──────────────────────────────────────────────


class ErrorResponse(BaseModel):
    detail: str = Field(..., description="Human-readable error description")
    error_code: Optional[str] = Field(default=None, description="Machine-readable error code")
