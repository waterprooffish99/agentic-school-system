"""
ASMS SQLAlchemy ORM Models.

All models inherit from ASMSBase, which enforces multi-tenancy
via a mandatory tenant_id column with database-level constraints.
"""

import re
import uuid
from datetime import UTC, datetime
from typing import Any, Optional

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import DeclarativeBase, declared_attr, relationship # Added relationship

# ── Enum values ───────────────────────────────────────────────────

USER_ROLES = ["SuperAdmin", "Principal", "Teacher", "Accountant", "Parent", "Student"]
ATTENDANCE_STATUSES = ["Present", "Absent", "Late", "Leave"]
LANGUAGES = ["en", "ur"]
TXN_TYPES = ["FeeCollection", "SalaryPayment", "Expense"]
TXN_STATUSES = ["Pending", "Completed", "Rejected", "QueuedForApproval"]
APPROVAL_STATUSES = ["Approved", "Rejected", "PendingApproval"]


def _now_utc() -> datetime:
    return datetime.now(UTC)


# ── Base ──────────────────────────────────────────────────────────


class Base(DeclarativeBase):
    __allow_unmapped__ = True

    @declared_attr.directive
    def __tablename__(cls) -> str:  # noqa: N805
        return "asms_" + re.sub(r"(?<!^)(?=[A-Z])", "_", cls.__name__).lower()


def _pk():
    return Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=text("gen_random_uuid()"))

def _tenant_id():
    return Column(PG_UUID(as_uuid=True), ForeignKey("asms_tenants.id", ondelete="CASCADE"), nullable=False, index=True)

def _timestamps():
    return (
        Column(DateTime(timezone=True), nullable=False, default=_now_utc),
        Column(DateTime(timezone=True), nullable=False, default=_now_utc, onupdate=_now_utc),
    )


# ── Tenant ────────────────────────────────────────────────────────


class Tenant(Base):
    """School tenant — top-level isolation boundary."""

    __tablename__ = "asms_tenants"
    __allow_unmapped__ = True

    id = _pk()
    tenant_id = None  # type: ignore[assignment]
    created_at, updated_at = _timestamps()

    name = Column(String(255), nullable=False)
    domain = Column(String(255), unique=True, nullable=False, index=True)
    config = Column(JSONB, nullable=False, default=dict)

    def __repr__(self) -> str:
        return f"<Tenant(id={self.id}, name='{self.name}')>"


# ── User ──────────────────────────────────────────────────────────


class User(Base):
    """Staff/parent/student login account."""

    __tablename__ = "asms_users"
    __allow_unmapped__ = True
    __table_args__ = (
        UniqueConstraint("tenant_id", "email", name="uq_users_tenant_email"),
        Index("ix_users_tenant_id", "tenant_id"),
    )

    id = _pk()
    tenant_id = _tenant_id()
    created_at, updated_at = _timestamps()

    email = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(SAEnum(*USER_ROLES, name="user_role"), nullable=False, index=True)
    full_name = Column(String(255), nullable=False)
    preferred_language = Column(SAEnum(*LANGUAGES, name="preferred_language"), nullable=False, default=LANGUAGES[0])

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email='{self.email}', role='{self.role}')>"


# ── Student ───────────────────────────────────────────────────────


class Student(Base):
    """Student demographic/academic record."""

    __tablename__ = "asms_students"
    __allow_unmapped__ = True
    __table_args__ = (
        UniqueConstraint("tenant_id", "student_id", name="uq_students_tenant_sid"),
        Index("ix_students_tenant_id", "tenant_id"),
        Index("ix_students_parent_id", "parent_user_id"),
    )

    id = _pk()
    tenant_id = _tenant_id()
    created_at, updated_at = _timestamps()

    user_id = Column(PG_UUID(as_uuid=True), ForeignKey("asms_users.id", ondelete="SET NULL"), nullable=True)
    student_id = Column(String(64), nullable=False, comment="School-specific identifier")
    full_name = Column(String(255), nullable=False)
    class_name = Column(String(64), nullable=False)
    section = Column(String(16), nullable=False, default="A")
    parent_user_id = Column(PG_UUID(as_uuid=True), ForeignKey("asms_users.id", ondelete="SET NULL"), nullable=False)
    academic_record = Column(JSONB, nullable=False, default=dict)
    medical_info = Column(JSONB, nullable=False, default=dict)
    disciplinary_info = Column(JSONB, nullable=False, default=dict)

    def __repr__(self) -> str:
        return f"<Student(id={self.id}, sid='{self.student_id}', name='{self.full_name}')>"


# ── ClassSection ──────────────────────────────────────────────────


class ClassSection(Base):
    """Class/section grouping for organizational scoping."""

    __tablename__ = "asms_class_sections"
    __allow_unmapped__ = True
    __table_args__ = (
        UniqueConstraint("tenant_id", "class_name", "section", name="uq_classes_tenant_cs"),
        Index("ix_classes_tenant_id", "tenant_id"),
    )

    id = _pk()
    tenant_id = _tenant_id()
    created_at, updated_at = _timestamps()

    class_name = Column(String(64), nullable=False)
    section = Column(String(16), nullable=False)
    teacher_id = Column(PG_UUID(as_uuid=True), ForeignKey("asms_users.id", ondelete="SET NULL"), nullable=True)
    academic_year = Column(String(16), nullable=False)
    description = Column(Text, nullable=True)

    # ORM Relationships
    teacher = relationship("User", backref="class_sections", foreign_keys=[teacher_id], lazy="joined")

    def __repr__(self) -> str:
        return f"<ClassSection(id={self.id}, name='{self.class_name}-{self.section}')>"


# ── AttendanceRecord ──────────────────────────────────────────────


class AttendanceRecord(Base):
    """
    Daily attendance with offline sync tracking.

    Idempotency key: (student_id, date, client_timestamp)
    Last-Writer-Wins: newer client_timestamp wins on conflict.
    """

    __tablename__ = "asms_attendance_records"
    __allow_unmapped__ = True
    __table_args__ = (
        UniqueConstraint("student_id", "date", "client_timestamp", name="uq_att_student_date_cts"),
        Index("ix_attendance_tenant_id", "tenant_id"),
        Index("ix_attendance_student_id", "student_id"),
        Index("ix_attendance_date", "date"),
        Index("ix_attendance_is_synced", "is_synced"),
    )

    id = _pk()
    tenant_id = _tenant_id()
    created_at, updated_at = _timestamps()

    student_id = Column(PG_UUID(as_uuid=True), ForeignKey("asms_students.id", ondelete="CASCADE"), nullable=False)
    date = Column(Date, nullable=False)
    status = Column(SAEnum(*ATTENDANCE_STATUSES, name="attendance_status"), nullable=False)
    recorded_by = Column(PG_UUID(as_uuid=True), ForeignKey("asms_users.id", ondelete="SET NULL"), nullable=False)
    is_synced = Column(Boolean, nullable=False, default=True)
    client_timestamp = Column(DateTime(timezone=True), nullable=False)

    def __repr__(self) -> str:
        return f"<Attendance(id={self.id}, student={self.student_id}, date={self.date}, status='{self.status}')>"


# ── Transaction ───────────────────────────────────────────────────


class Transaction(Base):
    """Financial ledger — all writes require HITL approval."""

    __tablename__ = "asms_transactions"
    __allow_unmapped__ = True
    __table_args__ = (
        Index("ix_txn_tenant_id", "tenant_id"),
        Index("ix_txn_user_id", "user_id"),
        Index("ix_txn_status", "status"),
        Index("ix_txn_approval", "approval_status"),
    )

    id = _pk()
    tenant_id = _tenant_id()
    created_at, updated_at = _timestamps()

    user_id = Column(PG_UUID(as_uuid=True), ForeignKey("asms_users.id", ondelete="SET NULL"), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    type = Column(SAEnum(*TXN_TYPES, name="txn_type"), nullable=False)
    status = Column(SAEnum(*TXN_STATUSES, name="txn_status"), nullable=False, default=TXN_STATUSES[3])
    approval_status = Column(SAEnum(*APPROVAL_STATUSES, name="approval_status"), nullable=False, default=APPROVAL_STATUSES[2])
    approved_by = Column(PG_UUID(as_uuid=True), ForeignKey("asms_users.id", ondelete="SET NULL"), nullable=True)
    reason = Column(Text, nullable=True)

    def __repr__(self) -> str:
        return f"<Transaction(id={self.id}, amount={self.amount}, status='{self.status}')>"
