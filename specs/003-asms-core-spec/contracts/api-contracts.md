# API Contracts: ASMS Core

**Date**: 2026-04-10
**Feature**: 003-asms-core-spec
**Base URL**: `http://localhost:8000`
**Auth**: Bearer JWT (all endpoints except `/v1/auth/login`)

---

## Authentication

### POST /v1/auth/login

Authenticate user and return JWT tokens.

**Request**:
```json
{
  "email": "principal@alphatest.edu",
  "password": "Test1234!",
  "domain": "school-alpha-test"
}
```

**Response (200)**:
```json
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "role": "Principal",
  "token_type": "bearer"
}
```

**Response (401)**:
```json
{
  "detail": "Invalid credentials"
}
```

**Response (404)**:
```json
{
  "detail": "Tenant not found"
}
```

---

## AI Chat

### POST /v1/chat

Send message to AI Supervisor Agent.

**Auth**: Bearer JWT
**Role**: Any authenticated user

**Request**:
```json
{
  "messages": [
    {"role": "user", "content": "Show attendance trends for Class 10"}
  ],
  "locale": "en"
}
```

**Response (200)**:
```json
{
  "text": "Here are the attendance trends for Class 10...",
  "usage": {
    "prompt_tokens": 123,
    "completion_tokens": 45,
    "total_tokens": 168
  }
}
```

**Response (503)**:
```json
{
  "detail": "AI service is not configured. Set GEMINI_API_KEY in .env."
}
```

---

## Attendance

### POST /v1/attendance

Record single attendance entry.

**Auth**: Bearer JWT
**Role**: `Teacher` or above

**Request**:
```json
{
  "student_id": "uuid-here",
  "date": "2026-04-10",
  "status_attendance": "Present"
}
```

**Response (201)**:
```json
{
  "id": "uuid",
  "student_id": "uuid",
  "date": "2026-04-10",
  "status": "Present",
  "recorded_by": "uuid",
  "created_at": "2026-04-10T10:30:00Z"
}
```

**Response (404)**: Student not found in tenant.
**Response (409)**: Record already exists for this student/date.

---

### GET /v1/attendance

List attendance records with filters.

**Query params**: `date`, `class_name`, `student_id`, `limit` (default 100), `offset` (default 0)

**Response (200)**: Array of `AttendanceRecord` objects.

---

### POST /v1/attendance/sync

Batch sync offline attendance records.

**Auth**: Bearer JWT
**Role**: `Teacher` or above

**Request**:
```json
{
  "records": [
    {
      "student_id": "uuid",
      "date": "2026-04-10",
      "status": "Present",
      "client_timestamp": "2026-04-10T09:00:00Z"
    }
  ]
}
```

**Response (200)**:
```json
{
  "synced": 1,
  "conflicts": []
}
```

---

### GET /v1/attendance/{attendance_id}

Get single attendance record.

### GET /v1/attendance/student/{student_id}

Get all attendance records for a student.

**Query params**: `from`, `to` (date range)

---

## Finance & HITL

### POST /v1/finance/transactions

Queue financial transaction for HITL approval.

**Auth**: Bearer JWT
**Role**: Any authenticated user

**Request**:
```json
{
  "user_id": "uuid",
  "amount": 5000.00,
  "type": "FeeCollection",
  "reason": "Late fee waiver for Ahmed Ali"
}
```

**Response (201)**:
```json
{
  "id": "uuid",
  "tenant_id": "uuid",
  "user_id": "uuid",
  "amount": 5000.00,
  "type": "FeeCollection",
  "status": "QueuedForApproval",
  "approval_status": "PendingApproval",
  "reason": "Late fee waiver for Ahmed Ali",
  "created_at": "2026-04-10T10:30:00Z"
}
```

---

### GET /v1/finance/transactions

List financial transactions.

**Auth**: Bearer JWT
**Role**: `Principal` or above
**Query params**: `approval_status`, `type`, `user_id`, `limit`, `offset`

**Response (200)**: Array of `Transaction` objects.

---

### PATCH /v1/finance/transactions/{id}/approve

Approve pending transaction (HITL gate).

**Auth**: Bearer JWT
**Role**: `Accountant` or `Principal`

**Response (200)**:
```json
{
  "status": "Approved",
  "executed_at": "2026-04-10T10:30:00Z"
}
```

**Response (404)**: Transaction not found.
**Response (409)**: Transaction cannot be approved (already processed).

---

### PATCH /v1/finance/transactions/{id}/reject

Reject pending transaction.

**Auth**: Bearer JWT
**Role**: `Accountant` or `Principal`

**Response (200)**:
```json
{
  "status": "Rejected",
  "rejected_at": "2026-04-10T10:30:00Z"
}
```

---

## Agent Skills

### POST /v1/skills/query_database

Execute read-only SQL query (Agent Skill: `query_database`).

**Auth**: Bearer JWT
**Role**: `Principal` or above

**Request**:
```json
{
  "sql": "SELECT COUNT(*) FROM asms_attendance_record WHERE date >= :start_date",
  "params": {"start_date": "2026-04-01"},
  "limit": 100
}
```

**Response (200)**:
```json
{
  "rows": [{"count": 1250}],
  "count": 1,
  "execution_time_ms": 12,
  "columns": ["count"]
}
```

**Response (400)**: Invalid SQL or security violation (write operation detected).
**Response (408)**: Query timed out (5s limit).

**Security**: Only `SELECT` statements allowed. `INSERT/UPDATE/DELETE/DDL` blocked by SQL sanitizer. `tenant_id` auto-injected into query params.

---

## Error Response Schema

All error responses follow this shape:

```json
{
  "detail": "Human-readable error message"
}
```

**HTTP Status Codes**:
- `400` — Bad Request (validation failure)
- `401` — Unauthorized (invalid/missing token)
- `403` — Forbidden (insufficient role)
- `404` — Not Found (resource doesn't exist)
- `408` — Request Timeout (query exceeded limit)
- `409` — Conflict (state transition not allowed)
- `422` — Unprocessable Entity (Pydantic validation)
- `500` — Internal Server Error
- `503` — Service Unavailable (AI service not configured)
