#!/usr/bin/env uv run
"""
ASMS Database Seeder Script.

Injects test data into the database for development and testing.
Creates a tenant, users, students, and recent attendance records
so the Supervisor Agent has real data to query.

Usage:
    cd backend
    uv run scripts/seed_db.py

Prerequisites:
    - DATABASE_URL must be set in .env
    - Database must be created and migrations applied
"""

import asyncio
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from uuid import UUID

# Add backend/src to path so we can import our models
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from src.core.config import get_settings
from src.models import (
    AttendanceRecord,
    Base,
    ClassSection,
    Student,
    Tenant,
    Transaction,
    User,
)

# ── Constants ────────────────────────────────────────────────────────────

TEST_TENANT_DOMAIN = "school-alpha-test"
TEST_TENANT_NAME = "Alpha Test Academy"
DEFAULT_PASSWORD = "Test1234!"  # Hashed below

# ── Helpers ──────────────────────────────────────────────────────────────


def hash_password(password: str) -> str:
    """Simple password hash for test data. In production, use bcrypt/argon2."""
    import hashlib

    return f"test_hash:${hashlib.sha256(password.encode()).hexdigest()}"


# ── Seeder ───────────────────────────────────────────────────────────────


async def seed_db() -> None:
    """Create test tenant, users, students, and attendance records."""
    settings = get_settings()

    engine = create_async_engine(settings.database_url, echo=True)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as db:
        # ── 1. Tenant ────────────────────────────────────────────────
        existing = await db.execute(
            select(Tenant).where(Tenant.domain == TEST_TENANT_DOMAIN)
        )
        tenant = existing.scalar_one_or_none()

        if tenant:
            print(f"  ⏭️  Tenant '{TEST_TENANT_DOMAIN}' already exists (id={tenant.id})")
        else:
            tenant = Tenant(
                name=TEST_TENANT_NAME,
                domain=TEST_TENANT_DOMAIN,
                config={"locale": "en", "timezone": "Asia/Karachi"},
            )
            db.add(tenant)
            await db.flush()
            print(f"  ✅ Created tenant: {tenant.name} (id={tenant.id})")

        tenant_id = tenant.id

        # ── 2. Users ─────────────────────────────────────────────────
        hashed = hash_password(DEFAULT_PASSWORD)

        users_data = [
            {
                "email": "principal@alphatest.edu",
                "role": "Principal",
                "full_name": "Dr. Sarah Ahmed",
                "preferred_language": "en",
            },
            {
                "email": "teacher.khan@alphatest.edu",
                "role": "Teacher",
                "full_name": "Mr. Asad Khan",
                "preferred_language": "en",
            },
            {
                "email": "parent.fatima@alphatest.edu",
                "role": "Parent",
                "full_name": "Mrs. Fatima Noor",
                "preferred_language": "ur",
            },
            {
                "email": "accountant@alphatest.edu",
                "role": "Accountant",
                "full_name": "Mr. Bilal Hussain",
                "preferred_language": "en",
            },
        ]

        users: dict[str, User] = {}
        for ud in users_data:
            existing_user = await db.execute(
                select(User).where(
                    User.tenant_id == tenant_id, User.email == ud["email"]
                )
            )
            user = existing_user.scalar_one_or_none()
            if user:
                print(f"  ⏭️  User '{ud['email']}' already exists")
            else:
                user = User(
                    tenant_id=tenant_id,
                    email=ud["email"],
                    hashed_password=hashed,
                    role=ud["role"],
                    full_name=ud["full_name"],
                    preferred_language=ud["preferred_language"],
                )
                db.add(user)
                await db.flush()
                print(f"  ✅ Created {ud['role']}: {ud['full_name']}")
            users[ud["role"]] = user

        # ── 3. Class/Section ─────────────────────────────────────────
        class_name = "Class 10"
        section = "A"

        existing_class = await db.execute(
            select(ClassSection).where(
                ClassSection.tenant_id == tenant_id,
                ClassSection.class_name == class_name,
                ClassSection.section == section,
            )
        )
        cls = existing_class.scalar_one_or_none()

        if cls:
            print(f"  ⏭️  Class '{class_name}-{section}' already exists")
        else:
            cls = ClassSection(
                tenant_id=tenant_id,
                class_name=class_name,
                section=section,
                teacher_id=users["Teacher"].id,
                academic_year="2025-2026",
                description="Science Group",
            )
            db.add(cls)
            await db.flush()
            print(f"  ✅ Created class: {class_name} Section {section}")

        # ── 4. Students ──────────────────────────────────────────────
        students_data = [
            {
                "student_id": "STU-2025-001",
                "full_name": "Ahmed Ali",
                "parent_name": "Mrs. Fatima Noor",
            },
            {
                "student_id": "STU-2025-002",
                "full_name": "Ayesha Tariq",
                "parent_name": "Mr. Tariq Mehmood",
            },
            {
                "student_id": "STU-2025-003",
                "full_name": "Hassan Raza",
                "parent_name": "Mr. Raza Ali",
            },
            {
                "student_id": "STU-2025-004",
                "full_name": "Zainab Malik",
                "parent_name": "Mrs. Nadia Malik",
            },
            {
                "student_id": "STU-2025-005",
                "full_name": "Omar Farooq",
                "parent_name": "Mr. Farooq Ahmed",
            },
        ]

        students: list[Student] = []
        for sd in students_data:
            existing_student = await db.execute(
                select(Student).where(
                    Student.tenant_id == tenant_id,
                    Student.student_id == sd["student_id"],
                )
            )
            student = existing_student.scalar_one_or_none()
            if student:
                print(f"  ⏭️  Student '{sd['student_id']}' already exists")
                students.append(student)
            else:
                student = Student(
                    tenant_id=tenant_id,
                    student_id=sd["student_id"],
                    full_name=sd["full_name"],
                    class_name=class_name,
                    section=section,
                    parent_user_id=users["Parent"].id,
                    academic_record={"gpa": 3.5, "grade_level": "10"},
                    medical_info={"allergies": [], "blood_group": "O+"},
                    disciplinary_info={},
                )
                db.add(student)
                await db.flush()
                students.append(student)
                print(f"  ✅ Created student: {sd['full_name']} ({sd['student_id']})")

        # ── 5. Attendance Records (last 7 days) ──────────────────────
        today = date.today()
        statuses = ["Present", "Present", "Present", "Absent", "Late"]

        record_count = 0
        for days_ago in range(7):
            attendance_date = today - timedelta(days=days_ago)
            for student in students:
                # Skip if record already exists
                existing_att = await db.execute(
                    select(AttendanceRecord).where(
                        AttendanceRecord.student_id == student.id,
                        AttendanceRecord.date == attendance_date,
                    )
                )
                if existing_att.scalar_one_or_none():
                    continue

                import random

                status = random.choice(statuses)
                record = AttendanceRecord(
                    tenant_id=tenant_id,
                    student_id=student.id,
                    date=attendance_date,
                    status=status,
                    recorded_by=users["Teacher"].id,
                    is_synced=True,
                    client_timestamp=datetime.now(UTC) - timedelta(days=days_ago),
                )
                db.add(record)
                record_count += 1

        if record_count > 0:
            await db.flush()
            print(f"  ✅ Created {record_count} attendance records (last 7 days)")
        else:
            print(f"  ⏭️  Attendance records already exist for this period")

        # ── 6. Sample Pending Transaction ────────────────────────────
        existing_txn = await db.execute(
            select(Transaction).where(
                Transaction.tenant_id == tenant_id,
                Transaction.approval_status == "PendingApproval",
            )
        )
        if not existing_txn.scalar_one_or_none():
            txn = Transaction(
                tenant_id=tenant_id,
                user_id=students[0].parent_user_id,
                amount=5000.00,
                type="FeeCollection",
                status="QueuedForApproval",
                approval_status="PendingApproval",
                reason="Late fee waiver request for Ahmed Ali - Class 10",
            )
            db.add(txn)
            await db.flush()
            print(f"  ✅ Created pending transaction: PKR 5,000 fee waiver")
        else:
            print(f"  ⏭️  Pending transaction already exists")

        # ── Commit ───────────────────────────────────────────────────
        await db.commit()
        print("\n🎉 Database seeding complete!")
        print(f"\n   Test Credentials (password: {DEFAULT_PASSWORD}):")
        print(f"   Principal:  {users['Principal'].email}")
        print(f"   Teacher:    {users['Teacher'].email}")
        print(f"   Parent:     {users['Parent'].email}")
        print(f"   Accountant: {users['Accountant'].email}")
        print(f"\n   Tenant ID:  {tenant_id}")
        print(f"   Tenant:     {tenant.name} ({tenant.domain})")


# ── Main ─────────────────────────────────────────────────────────────────


if __name__ == "__main__":
    print("🌱 Starting ASMS database seeder...\n")
    try:
        asyncio.run(seed_db())
    except Exception as e:
        print(f"\n❌ Seeding failed: {e}")
        sys.exit(1)
