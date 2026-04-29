# Research: ASMS Core Architecture & Implementation Patterns

**Date**: 2026-04-10
**Feature**: 003-asms-core-spec
**Status**: Complete

---

## 1. Multi-Agent Orchestration Pattern

**Decision**: Supervisor-Worker model using LangChain's `AgentExecutor` with tool-calling.

**Rationale**:
- The Supervisor Agent acts as a router, classifying user intent and dispatching to specialized subagents (Data Analyst, Content Generator, Triage).
- Each subagent has a bounded "Skill" set (e.g., `query_database`, `generate_document`) — preventing scope creep and hallucination.
- This maps cleanly to the existing `/v1/chat` endpoint which already routes through `SupervisorAgent`.

**Alternatives considered**:
- **Single monolithic agent**: Rejected — too prone to hallucination, harder to audit, violates principle of least capability.
- **Rule-based routing only**: Rejected — inflexible, can't handle natural language variation.

**Open questions**:
- Langfuse integration for tracing agent steps (NFR-007) — needs API key configuration in `.env`.
- Grading Subagent and Content Generator not yet implemented — Phase 4 scope.

---

## 2. Offline-First PWA Strategy

**Decision**: IndexedDB via Dexie.js + Next.js service worker (`next-pwa`) + Last-Writer-Wins sync.

**Rationale**:
- **Dexie.js** provides a clean, promise-based API over IndexedDB — already installed in `package.json`.
- **`next-pwa`** is already configured and registers a service worker (`sw.js`) for background sync.
- **Last-Writer-Wins** is simplest CRDT strategy: client records include `client_timestamp`; server keeps the newer record on conflict.
- The `POST /v1/attendance/sync` endpoint already accepts batched offline records with conflict reporting.

**Alternatives considered**:
- **SQLite WASM**: Rejected — heavier bundle, Dexie is sufficient for attendance records.
- **Optimistic UI with rollback**: Rejected — too complex for MVP; simple queue-and-sync is reliable.

**Implementation details**:
1. Teacher records attendance → saved to Dexie (IndexedDB) with `status: 'pending_sync'`.
2. Service worker detects online → calls `POST /v1/attendance/sync` with batch.
3. Server processes each record: INSERT if new, UPDATE if client_timestamp > server timestamp, CONFLICT otherwise.
4. Response includes `{ synced: N, conflicts: [...] }` — client marks synced records as `synced: true`, surfaces conflicts to teacher.

---

## 3. HITL (Human-in-the-Loop) Financial Contract

**Decision**: Two-phase commit with explicit `approval_status` enum.

**Rationale**:
- Phase 1: `POST /v1/finance/transactions` → `status='QueuedForApproval'`, `approval_status='PendingApproval'`
- Phase 2: `PATCH /v1/finance/transactions/{id}/approve` (Principal/Accountant only) → `status='Completed'`, `approval_status='Approved'`
- Phase 3: `PATCH /v1/finance/transactions/{id}/reject` → `status='Rejected'`, `approval_status='Rejected'`
- RBAC middleware (`ACCOUNTANT_OR_ABOVE`) enforces role restriction at the API layer.
- The data model stores `approved_by` (UUID of approver) for audit trail.

**Alternatives considered**:
- **Soft-delete with admin override**: Rejected — too implicit, audit trail unclear.
- **Database-level constraints**: Rejected — application-level enforcement is more flexible for agent-initiated requests.

**Security note**: No financial record can reach `Completed` without passing through approval gate. This is enforced at API level (RBAC) and documented in the finance module docstring.

---

## 4. Multi-Tenant Isolation

**Decision**: JWT-based tenant scoping with `tenant_id` claim + middleware enforcement.

**Rationale**:
- On login, the tenant domain is validated, and `tenant_id` is embedded in the JWT.
- Every API endpoint extracts `tenant_id` from `TokenPayload` and adds it as a WHERE clause to all database queries.
- This prevents cross-tenant data leakage even if a user crafts malicious requests.
- The `get_current_user` dependency parses the JWT and returns `TokenPayload` with `tenant_id`, `role`, `user_id`.

**Alternatives considered**:
- **Schema-per-tenant**: Rejected — too expensive for SaaS scale, hard to migrate.
- **Row-level security (PostgreSQL RLS)**: Considered for future hardening, but application-level scoping is sufficient for MVP.

---

## 5. Bilingual RTL Support

**Decision**: `next-intl` with `[locale]` route segment + Tailwind RTL utilities.

**Rationale**:
- Next.js App Router supports `[locale]` dynamic segments natively.
- `next-intl` provides `useTranslations`, `useLocale`, and locale-aware date/number formatting.
- Tailwind's `rtl:` variant and `dir="rtl"` attribute handle layout mirroring.
- Urdu text uses a custom `font-urdu` class (Noto Nastaliq Urdu or similar).

**Implementation**:
- Locale files: `messages/en.json`, `messages/ur.json`
- Route structure: `/en/dashboard/principal`, `/ur/dashboard/principal`
- Language toggle in `PrincipalTopBar` switches locale and re-renders page with correct translations.
- Chat widget (`AIMentorChat`) respects locale for input direction (`dir={isRtl ? 'rtl' : 'ltr'}`) and sends `locale` parameter to the AI endpoint.

---

## 6. Database Session Management

**Decision**: Async SQLAlchemy session factory with FastAPI dependency injection.

**Rationale**:
- `get_db()` is an async generator that yields an `AsyncSession` per request, commits on success, rolls back on error.
- `get_db_session()` is the context manager wrapper — was incorrectly used in early endpoints (causing the 500 error), now fixed to use `get_db()`.
- Connection pooling is configured via `Settings.db_pool_size` and `db_max_overflow`.
- Redis pool initialized alongside PostgreSQL for caching and session storage.

**Lessons learned**:
- The `get_db_session` vs `get_db` bug caused a 500 error across all finance/attendance/chat endpoints. Fixed by replacing all `Depends(get_db_session)` with `Depends(get_db)`.

---

## 7. Charting & Analytics

**Decision**: Recharts for interactive dashboard charts.

**Rationale**:
- Recharts is React-native, composable, and works well with Tailwind.
- Installed as dependency (`npm install recharts`).
- `AttendanceTrends` widget uses a stacked `BarChart` (Present/Late/Absent) with responsive container.
- Tooltip labels are locale-aware (EN/UR).

**Alternatives considered**:
- **Chart.js**: Rejected — requires canvas, harder to style with Tailwind.
- **D3.js**: Rejected — overkill for simple bar/line charts, steep learning curve.

---

## 8. AI Chat Input Visibility Fix

**Issue**: Typed text was invisible (white on white background) in the AI Chat textarea.

**Root cause**: Missing explicit text color class on `<textarea>`. Browser default inherited white text from a parent gradient.

**Fix**: Added `text-slate-900 bg-white` to the textarea className in `AIMentorChat.tsx`.

---

## 9. Frontend Deployment Strategy

**Decision**: Hybrid — Next.js runs locally (`npm run dev` or `npm start`) during development, baked into Docker for production.

**Rationale**:
- Development: Local Next.js dev server on port 3000 for HMR and fast iteration.
- Production: `next build` + `next start` in a standalone Docker image (TBD — no frontend Dockerfile yet).
- Current state: Frontend container uses a pre-built image; local `npm run build && npm start` serves the latest code during active development.

**Open question**: Need to create `frontend/Dockerfile` for reproducible production builds before beta launch.

---

## 10. Summary of Resolved Unknowns

| Unknown | Resolution |
|---------|-----------|
| Database session bug | Fixed: replaced `get_db_session` with `get_db` in all endpoints |
| Chat input invisible | Fixed: added `text-slate-900 bg-white` |
| Offline sync strategy | IndexedDB (Dexie) + `next-pwa` + Last-Writer-Wins |
| Chart library | Recharts (stacked bar chart for attendance) |
| 404 sidebar routes | Created 5 page routes: attendance, finance, students, academics, settings |
| Missing frontend Dockerfile | TBD — Phase 5 (Beta Polish) |
| Langfuse observability | TBD — needs API key, Phase 5 |
| PDF document generation | TBD — Phase 4 (Academics) |
| Grading Subagent | TBD — Phase 4 |
| Content Generator | TBD — Phase 4 |
