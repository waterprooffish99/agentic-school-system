# Data Model: ASMS Core Entities

**Date**: 2026-04-10
**Feature**: 003-asms-core-spec

---

## Entity Relationship Overview

```
┌──────────┐       ┌──────────┐       ┌──────────────┐
│  Tenant  │──1:N──│   User   │──1:N──│  Attendance   │
│          │       │          │       │   Record      │
│          │──1:N──│ Student  │       └──────────────┘
│          │       │          │       
│          │──1:N──│  Class   │──1:N──│  Transaction  │
│          │       │ Section  │       └──────────────┘
└──────────┘       └──────────┘
```

---

## Entities

### Tenant

Represents a single school in the multi-tenant SaaS.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | PK, NOT NULL | Unique tenant identifier |
| `name` | VARCHAR(255) | NOT NULL | School display name |
| `domain` | VARCHAR(100) | UNIQUE, NOT NULL | Subdomain/slug for routing (e.g., `school-alpha-test`) |
| `config` | JSONB | | Locale, timezone, feature flags |
| `created_at` | TIMESTAMP | DEFAULT NOW() | Creation timestamp |

**Validation rules**:
- `domain` must be alphanumeric, hyphens allowed, 3–100 chars.
- `name` must be 2–255 chars.

---

### User

System users with roles and localized preferences.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | PK, NOT NULL | Unique user identifier |
| `tenant_id` | UUID | FK → Tenant.id, NOT NULL | Tenant isolation |
| `email` | VARCHAR(255) | UNIQUE per tenant, NOT NULL | Login email |
| `hashed_password` | VARCHAR(255) | NOT NULL | Argon2/bcrypt hash |
| `role` | ENUM | NOT NULL | `SuperAdmin`, `Principal`, `Teacher`, `Accountant`, `Parent`, `Student` |
| `full_name` | VARCHAR(255) | NOT NULL | Display name |
| `preferred_language` | VARCHAR(5) | DEFAULT 'en' | `en` or `ur` |
| `is_active` | BOOLEAN | DEFAULT true | Soft delete flag |
| `created_at` | TIMESTAMP | DEFAULT NOW() | Creation timestamp |
| `updated_at` | TIMESTAMP | DEFAULT NOW() | Last modification |

**Validation rules**:
- Email must be valid format (RFC 5322 simplified check).
- Password: min 8 chars, 1 uppercase, 1 lowercase, 1 digit, 1 special char.
- `role` must be one of the defined enum values.
- `(tenant_id, email)` must be unique.

**State transitions**:
- `is_active: true → false` on account deactivation (soft delete).

---

### Student

Central entity for student demographics and academic records.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | PK, NOT NULL | Unique student identifier |
| `tenant_id` | UUID | FK → Tenant.id, NOT NULL | Tenant isolation |
| `student_id` | VARCHAR(50) | UNIQUE per tenant, NOT NULL | Human-readable ID (e.g., `STU-2025-001`) |
| `full_name` | VARCHAR(255) | NOT NULL | Student display name |
| `class_name` | VARCHAR(50) | NOT NULL | Class assignment (e.g., `Class 10`) |
| `section` | VARCHAR(10) | NOT NULL | Section assignment (e.g., `A`) |
| `parent_user_id` | UUID | FK → User.id | Linked parent account |
| `academic_record` | JSONB | | GPA, grade level, transcript |
| `medical_info` | JSONB | | Allergies, blood group, conditions |
| `disciplinary_info` | JSONB | | Incident log |
| `created_at` | TIMESTAMP | DEFAULT NOW() | Enrollment date |

**Validation rules**:
- `class_name` and `section` must reference an existing `ClassSection` record.
- `parent_user_id` must reference a User with role `Parent` in the same tenant.

---

### ClassSection

Academic class and section grouping.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | PK, NOT NULL | Unique class identifier |
| `tenant_id` | UUID | FK → Tenant.id, NOT NULL | Tenant isolation |
| `class_name` | VARCHAR(50) | NOT NULL | Class name (e.g., `Class 10`) |
| `section` | VARCHAR(10) | NOT NULL | Section letter (e.g., `A`) |
| `teacher_id` | UUID | FK → User.id | Homeroom teacher |
| `academic_year` | VARCHAR(20) | NOT NULL | Academic year (e.g., `2025-2026`) |
| `description` | TEXT | | Optional description |

**Validation rules**:
- `(tenant_id, class_name, section, academic_year)` must be unique.
- `teacher_id` must reference a User with role `Teacher` in the same tenant.

---

### AttendanceRecord

Individual attendance entry for a student on a given date.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | PK, NOT NULL | Unique record identifier |
| `tenant_id` | UUID | FK → Tenant.id, NOT NULL | Tenant isolation |
| `student_id` | UUID | FK → Student.id, NOT NULL | Student being tracked |
| `date` | DATE | NOT NULL | Attendance date |
| `status` | ENUM | NOT NULL | `Present`, `Absent`, `Late`, `Leave` |
| `recorded_by` | UUID | FK → User.id | Teacher who recorded |
| `is_synced` | BOOLEAN | DEFAULT false | Offline sync flag |
| `client_timestamp` | TIMESTAMP | | Client-side timestamp for conflict resolution |
| `created_at` | TIMESTAMP | DEFAULT NOW() | Server creation time |

**Validation rules**:
- `(student_id, date)` must be unique (one record per student per day).
- `status` must be one of the defined enum values.
- `client_timestamp` used for Last-Writer-Wins in offline sync.

**State transitions** (offline sync):
1. Teacher records offline → `is_synced: false`, stored in IndexedDB.
2. Background sync → `POST /v1/attendance/sync`.
3. Server processes → `is_synced: true`, conflict resolution applied.

---

### Transaction

Financial ledger entry with HITL approval workflow.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | PK, NOT NULL | Unique transaction identifier |
| `tenant_id` | UUID | FK → Tenant.id, NOT NULL | Tenant isolation |
| `user_id` | UUID | FK → User.id | Associated user (parent/teacher) |
| `amount` | DECIMAL(10,2) | NOT NULL, > 0 | Financial amount |
| `type` | ENUM | NOT NULL | `FeeCollection`, `SalaryPayment`, `Expense` |
| `status` | ENUM | NOT NULL | `QueuedForApproval`, `Completed`, `Rejected` |
| `approval_status` | ENUM | NOT NULL | `PendingApproval`, `Approved`, `Rejected` |
| `approved_by` | UUID | FK → User.id | Approver's user ID |
| `reason` | TEXT | | Human-readable description |
| `created_at` | TIMESTAMP | DEFAULT NOW() | Creation timestamp |
| `updated_at` | TIMESTAMP | DEFAULT NOW() | Last modification |

**Validation rules**:
- `amount` must be positive.
- `type` must be one of the defined enum values.

**State transitions** (HITL contract):
1. `POST /v1/finance/transactions` → `status='QueuedForApproval'`, `approval_status='PendingApproval'`
2. `PATCH .../approve` (Principal/Accountant) → `status='Completed'`, `approval_status='Approved'`
3. `PATCH .../reject` (Principal/Accountant) → `status='Rejected'`, `approval_status='Rejected'`
4. No other transitions allowed — enforced at API level.

**Invariant**: No transaction reaches `Completed` without passing through the approval gate.

---

## Indexes

| Table | Index | Purpose |
|-------|-------|---------|
| `User` | `(tenant_id, email)` | Login lookup, uniqueness |
| `Student` | `(tenant_id, student_id)` | Directory search |
| `AttendanceRecord` | `(student_id, date)` | Uniqueness + daily lookup |
| `AttendanceRecord` | `(tenant_id, date)` | Daily rollup queries |
| `Transaction` | `(tenant_id, approval_status)` | Pending approvals widget |
| `Transaction` | `(tenant_id, created_at DESC)` | Ledger listing |

---

## Migration Strategy

- **Alembic** manages PostgreSQL schema migrations.
- Each entity change generates a migration file in `backend/alembic/versions/`.
- Migrations are applied via `alembic upgrade head` during deployment.
- Rollback via `alembic downgrade -1`.

**Current state**: Tables created via `Base.metadata.create_all` in seeder script. Migration to Alembic needed before Phase 5 (Beta Polish).
