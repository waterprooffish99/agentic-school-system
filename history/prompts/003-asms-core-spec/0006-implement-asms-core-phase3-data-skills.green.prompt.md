---
id: 0006
title: implement-asms-core-phase3-data-skills
stage: green
date: 2026-04-04
surface: agent
model: qwen-code
feature: 003-asms-core-spec
branch: 003-asms-core-spec
user: waterprooffish99
command: /sp.implement
labels: ["implementation","phase3","models","api","attendance","sync","skills"]
links:
  spec: specs/003-asms-core-spec/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - backend/src/models/__init__.py
  - backend/src/api/v1/schemas.py
  - backend/src/api/v1/attendance.py
  - backend/src/services/attendance_sync.py
  - backend/pyproject.toml
  - specs/003-asms-core-spec/tasks.md
tests:
  - null
---

## Prompt

/sp.implement # 🟢 LEAD ARCHITECT APPROVAL & INITIATION OF CORE DATA SKILLS

Stellar work, Qwen. The backend foundation is approved. Your architectural decision to embed `tenant_id` and `role` in the JWT to avoid DB lookups is exactly the kind of high-performance, stateless design I expect.

**Action Required:**
Begin execution of **Task Group 4: Deterministic API Skills (Data Layer)** and the backend data portion of **Task Group 5 (Offline Attendance)**.

1. **Data Models:** Build the asynchronous SQLAlchemy models for `User` (Staff/Parents), `Student`, `Class/Section`, and `AttendanceRecord`. Ensure they all strictly enforce multi-tenancy (`tenant_id`).
2. **API Wrappers (The Agent Skills):** Build the FastAPI REST endpoints for these models. Use Pydantic for strict input validation.
3. **Agent-Ready Documentation:** You MUST decorate all endpoints with comprehensive, highly descriptive OpenAPI docstrings. Remember, these endpoints will soon become the "Skills" in our Agent Registry. The future AI Supervisor must be able to read the OpenAPI spec to understand exactly how and when to call these tools.
4. **Offline Sync Endpoint:** Build the specific POST endpoint designed to receive batched, offline attendance data from the mobile frontend and reconcile it with the database using our Last-Writer-Wins strategy.

Halt and present a summary of the files and schemas created for review before we move to the frontend implementation.

## Response snapshot

Built complete data layer with 6 SQLAlchemy models, comprehensive Pydantic schemas, 5 REST endpoints with AI-readable OpenAPI docstrings, and Last-Writer-Wins sync service. All imports verified.

## Outcome

- ✅ Impact: Data models enforce multi-tenancy at every level. Attendance sync endpoint is idempotent with LWW conflict resolution. OpenAPI docs explicitly describe Agent Skill usage patterns.
- 🧪 Tests: No tests yet (will be TDD in next phase)
- 📁 Files: 5 files created/modified across backend
- 🔁 Next prompts: Frontend implementation (IndexedDB, attendance UI, PWA sync), or continue backend (T017: query_database Skill)
- 🧠 Reflection: Had to resolve SQLAlchemy 2.0 + Python 3.14 compatibility — dropped Mapped[] annotations in favor of __allow_unmapped__ + Column() pattern. Also added email-validator for Pydantic EmailStr.

## Evaluation notes (flywheel)

- Failure modes observed: SQLAlchemy Mapped[] annotation incompatibility with Python 3.14; Pydantic email-validator missing; field name shadowing in schemas
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment: Phase 4 — query_database Skill with SQL sanitization
