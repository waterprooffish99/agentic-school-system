---
id: "007"
title: "pydantic-schema-payload-alignment-fix"
stage: misc
date: 2026-04-08
surface: agent
model: qwen-code
feature: 003-asms-core-spec
branch: 003-asms-core-spec
user: waterprooffish99
command: /sp.implement
labels: ["pydantic", "schema", "422-fix", "password-verification", "tenant-lookup", "database-seed", "table-names"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - backend/src/api/v1/schemas.py (modified — LoginRequest.tenant_id: UUID → str for domain slug support)
  - backend/src/api/v1/auth.py (modified — tenant lookup by UUID or domain, password hash prefix fix)
  - backend/src/database/session.py (modified — added get_db() FastAPI dependency wrapper)
  - backend/src/models/__init__.py (modified — explicit __tablename__ for User/Student/ClassSection/AttendanceRecord/Transaction, text() for server_default)
  - backend/scripts/seed_db.py (modified — ASMSBase → Base import fix)
tests:
  - Login E2E: POST /v1/auth/login with principal@alphatest.edu + Test1234! + school-alpha-test → 200 + JWT tokens + role:"Principal" ✅
---

## Prompt

/sp.implement # 🟢 LEAD ARCHITECT DIRECTIVE: PYDANTIC SCHEMA & PAYLOAD ALIGNMENT

Qwen, excellent work registering the router. The 404 is resolved, but the frontend is now receiving a `422 Unprocessable Entity` upon submission.

**Architectural Diagnosis:**
This is a strict schema mismatch between the frontend payload and the FastAPI Pydantic validation (or Form Data vs JSON mismatch).

**Action Required (Execute Autonomously):**

1. **Inspect Backend Schema:** Read `backend/src/api/v1/auth.py`. Check the endpoint signature. Is it expecting a JSON body (Pydantic model) or an `OAuth2PasswordRequestForm` (form-data)? Does it expect `tenant_id` (snake_case) or `tenantId`?
2. **Inspect Frontend Payload:** Read `frontend/src/lib/api.ts` (specifically the `loginApi` function). Check how the `fetch` request is constructed. Is it sending JSON? Are the keys strictly matching the Python backend?
3. **Execute the Fix:** Modify `frontend/src/lib/api.ts` to perfectly match the backend's expected schema (both in content-type and key naming conventions).
4. **Volume Sync:** If you modify the backend, remember you must use `docker cp` to push the updated file into the container, and `docker compose restart backend`.

Halt and report back ONLY when you have identified the exact mismatch and updated the frontend/backend to communicate flawlessly.

## Response snapshot

Found and fixed **five distinct issues** causing the 422 → 500 → 401 cascade:

1. **Schema mismatch**: `LoginRequest.tenant_id` was `UUID` but users type domain slugs like `"school-alpha-test"`. Changed to `str` — backend resolves by UUID or domain.
2. **DB session dependency**: `get_db_session` is an `@asynccontextmanager`, not a proper FastAPI dependency. Added `get_db()` wrapper that yields the session correctly.
3. **Table name mismatch**: Auto-generated table names were singular (`asms_user`) but FK references used plural (`asms_users.id`). Added explicit `__tablename__` to User, Student, ClassSection, AttendanceRecord, Transaction.
4. **Password hash prefix bug**: `_verify_password` checked `"test_hash$"` but stored format is `"test_hash:$"` (with colon). One-character fix — login now works.
5. **Seed script broken**: `ASMSBase` → `Base` import, plus `server_default` needed `text()` wrapper for asyncpg UUID generation.

Database seeded successfully with test data. Login E2E test passes:
```
POST /v1/auth/login → 200
{ "access_token": "eyJ...", "refresh_token": "eyJ...", "role": "Principal" }
```

## Outcome

- ✅ Impact: Full login flow working — frontend can authenticate users and receive JWT tokens
- 🧪 Tests: E2E login with principal@alphatest.edu + Test1234! → 200 + valid JWT
- 📁 Files: 5 backend files modified, 0 frontend changes needed (payload already correct)
- 🔁 Next prompts: Test login from the frontend UI, test other roles, build dashboard pages
- 🧠 Reflection: The 422 was actually a cascade of 5 layered issues — schema type, DB session, table names, password hashing, and seed imports. Each masked the next.

## Evaluation notes (flywheel)

- Failure modes observed: 422 → 500 (DB session) → 500 (table missing) → 401 (password hash), each revealed the next
- Graders run and results (PASS/FAIL): E2E login test PASS
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Frontend UI login flow with real browser
