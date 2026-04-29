---
description: "Task list for ASMS Core Multi-Agent Orchestration Architecture"
---

# Tasks: ASMS Core Multi-Agent Orchestration

**Input**: Design documents from `/specs/003-asms-core-spec/`
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, contracts/ ✅, quickstart.md ✅

**Current State**: Foundation is COMPLETED. Auth, JWT, Multi-tenancy, Dashboard Shell, AI Chat Widget, all 6 dashboard pages, Recharts chart, and all bug fixes are done. Remaining work focuses on wiring real data to UI, offline PWA, content generation, and production bake.

**Tests**: NOT requested — tasks focus on implementation only.

**Organization**: Tasks grouped by user story (US1–US4) per spec.md priorities, with Setup and Foundational phases for remaining infrastructure.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

---

## Phase 1: Attendance Room — Real Data Wiring (Active Sprint) 🎯 MVP

**Goal**: Connect the Attendance dashboard to real backend data with full CRUD. Replace mock data with live API calls.

**Independent Test**: Teacher can open `/dashboard/attendance`, see today's student list, toggle Present/Absent/Late per student, and verify records persist in PostgreSQL.

### Backend Verification

- [x] T001 [P] Inspect `backend/src/api/v1/attendance.py` — verify GET `/v1/attendance` endpoint returns records scoped to `tenant_id` with date/class_name/student_id filters, uses `Depends(get_db)`
- [x] T002 [P] Inspect `backend/src/api/v1/attendance.py` — verify POST `/v1/attendance` creates a record, checks student existence, returns 409 on duplicate `(student_id, date)`
- [x] T003 Verify `backend/src/api/v1/attendance.py` POST `/v1/attendance/sync` implements Last-Writer-Wins: compares `client_timestamp`, returns `{ synced: N, conflicts: [...] }`
- [x] T004 Confirm all attendance endpoints are registered in `backend/src/main.py` router includes

### Frontend API Wiring

- [x] T005 [P] Update `frontend/src/lib/api.ts` — add strongly-typed `fetchAttendance(date?, class?, studentId?, limit?, offset?)` function returning `AttendanceRecord[]`
- [x] T006 [P] Update `frontend/src/lib/api.ts` — add `createAttendance(studentId, date, status)` mutation function
- [x] T007 [P] Update `frontend/src/lib/api.ts` — add `syncAttendance(records)` batch function

### UI Construction

- [x] T008 [US4] Overhaul `frontend/src/app/[locale]/dashboard/attendance/page.tsx` — replace any remaining mock data with `fetchAttendance()` call on mount, populate real student list from backend, wire toggle buttons (Present/Absent/Late) to `createAttendance()`, add visual status feedback on success/error

### MANUAL GATE (STOP)

> ⛔ **HALT EXECUTION.** Instruct the user to:
> 1. Open browser → login as Principal → navigate to Attendance tab
> 2. Verify student list loads from real data
> 3. Toggle a student's status and confirm the UI updates
> 4. Refresh page and confirm the change persisted
> 
> **Wait for explicit user confirmation before proceeding to Phase 2.**

---

## Phase 2: Finance Room — Ledger Integration

**Goal**: Connect Finance dashboard to real transaction data. Wire existing HITL approval logic into the finance page.

**Independent Test**: Principal can view transaction ledger, filter by approval status, and approve/reject a pending transaction with UI feedback.

### Backend Verification

- [x] `T009`: Inspect `backend/src/api/v1/finance.py`. Verify `GET /v1/finance/transactions` returns tenant-scoped records with `approval_status` and `type` filters, using `Depends(get_db)`.
- [x] T010 [P] Inspect `backend/src/api/v1/finance.py` — verify PATCH `/{id}/approve` enforces `ACCOUNTANT_OR_ABOVE` RBAC, transitions `PendingApproval → Approved`
- [x] T011 [P] Inspect `backend/src/api/v1/finance.py` — verify PATCH `/{id}/reject` enforces RBAC, transitions to `Rejected`
- [x] T012 Confirm all finance endpoints are registered in `backend/src/main.py`

### Frontend API Wiring

- [x] T013 [P] Update `frontend/src/lib/api.ts` — add `fetchTransactions(approvalStatus?, type?, limit?, offset?)` function
- [x] T014 [P] Update `frontend/src/lib/api.ts` — add `approveTransaction(id)` and `rejectTransaction(id)` mutation functions

### UI Construction

- [x] T015 [US1] Overhaul `frontend/src/app/[locale]/dashboard/finance/page.tsx` — replace any mock data with `fetchTransactions()`, wire status filter buttons to API calls, integrate Approve/Reject actions from existing `HITLWidget` logic into the finance table rows, add toast/notification on success

### MANUAL GATE (STOP)

> ⛔ **HALT EXECUTION.** Instruct the user to:
> 1. Open browser → Finance tab → verify transaction ledger loads
> 2. Filter by "PendingApproval" → see pending items
> 3. Approve a transaction → confirm status updates to "Approved"
> 4. Refresh → confirm change persisted
> 
> **Wait for explicit user confirmation before proceeding to Phase 3.**

---

## Phase 3: Student Directory — Backend API + Search

**Goal**: Create student backend API and wire the frontend directory to real data.

**Independent Test**: User can search for a student by name or ID, view their profile card with class, GPA, and parent info.

### Backend API (New)

- [x] T016 [US3] Create `backend/src/api/v1/students.py` — implement GET `/v1/students` with search (`q`), class, section filters; tenant-scoped; pagination
- [x] T017 [US3] Create `backend/src/api/v1/students.py` — implement GET `/v1/students/{student_id}` returning full profile (academic_record, medical_info JSONB fields)
- [x] T018 Register students router in `backend/src/main.py` under `/v1/students` prefix
- [x] T019 Add `StudentRead` Pydantic schema to `backend/src/api/v1/schemas.py` with fields: id, student_id, full_name, class_name, section, parent_name (joined), gpa

### Frontend API Wiring

- [x] T020 [P] Update `frontend/src/lib/api.ts` — add `fetchStudents(search?, class?, limit?, offset?)` and `fetchStudent(id)` functions

### UI Construction

- [x] T021 [US3] Overhaul `frontend/src/app/[locale]/dashboard/students/page.tsx` — replace mock `MOCK_STUDENTS` array with `fetchStudents()` call, wire search input to API `q` param, add debounce (300ms), display real student cards with class/GPA from backend, clicking a card opens a slide-out panel (`<StudentDetailPanel>`) with full profile

### MANUAL GATE (STOP)

> ⛔ **HALT EXECUTION.** Instruct the user to:
> 1. Open Students tab → verify directory loads with real data
> 2. Type "Ahmed" in search → confirm results filter
> 3. Click a student card → verify detail panel opens with profile data
> 
> **Wait for explicit user confirmation before proceeding to Phase 4.**

---

## Phase 4: Principal Analytics — Real KPI Data

**Goal**: Replace mock KPI cards with real aggregated data from PostgreSQL. Wire AI chat to real agent with database access.

**Independent Test**: Principal dashboard shows accurate student count, attendance %, pending revenue calculated from real database records.

### Backend Stats Endpoint (New)

- [x] T022 [US1] Create `backend/src/api/v1/stats.py` — implement GET `/v1/stats/dashboard` returning: `total_students` (COUNT from Student), `today_attendance_pct` (Present+Late / total for today's date), `pending_revenue` (SUM amount where approval_status='PendingApproval'), `approval_queue_count` (COUNT where approval_status='PendingApproval')
- [x] T023 Register stats router in `backend/src/main.py` under `/v1/stats` prefix
- [x] T024 Add `DashboardStats` Pydantic schema to `backend/src/api/v1/schemas.py`

### Frontend KPI Wiring

- [x] T025 [P] Update `frontend/src/lib/api.ts` — add `fetchDashboardStats()` function
- [x] T026 [US1] Update `frontend/src/components/dashboard/KPIGrid.tsx` — replace hardcoded mock values (`1,250`, `94%`, `PKR 245K`, `7`) with `fetchDashboardStats()` response, add loading skeleton while fetching, fallback to placeholder "—" on error

### AI Chat Enhancement

- [x] T027 [US1] Inspect `backend/src/agents/supervisor.py` — verify SupervisorAgent routes "attendance" and "fee" questions to Data Analyst Subagent with `query_database` skill
- [x] T028 [US1] Verify `backend/src/skills/db_query.py` SQL sanitizer blocks all non-SELECT operations, auto-injects `tenant_id` param, enforces 5s timeout
- [x] T029 [US1] Test end-to-end: send "How many students were absent yesterday?" via POST `/v1/chat` → verify agent generates SELECT query → returns formatted answer

### MANUAL GATE (STOP)

> ⛔ **HALT EXECUTION.** Instruct the user to:
> 1. Open Principal Dashboard → verify KPI cards show real numbers (not placeholders)
> 2. Open AI Chat → ask "Show me attendance trends" → verify agent returns data-backed answer
> 
> **Wait for explicit user confirmation before proceeding to Phase 5.**

---

## Phase 5: Offline Attendance — PWA Activation

**Goal**: Enable offline-first attendance recording via IndexedDB + background sync.

**Independent Test**: Teacher records attendance while offline (simulated), reconnects, and records sync to server without data loss.

### Frontend Offline Layer

- [ ] T030 [US4] Create `frontend/src/lib/offline-db.ts` — Dexie.js database with `attendance_records` table (id, student_id, date, status, client_timestamp, sync_status)
- [ ] T031 [US4] Create `frontend/src/lib/attendance-queue.ts` — queue manager: `queueAttendance(record)` saves to IndexedDB, `flushQueue()` calls `POST /v1/attendance/sync` with all `pending_sync` records, marks as `synced` on success
- [ ] T032 [US4] Update `frontend/src/app/[locale]/dashboard/attendance/page.tsx` — when offline (detect via `navigator.onLine`), toggle buttons save to `attendance-queue.ts` instead of direct API call, show "Queued (offline)" badge

### Service Worker Config

- [ ] T033 Verify `frontend/next.config.mjs` has `next-pwa` configured with runtime caching for `/v1/attendance/*` routes, background sync enabled
- [ ] T034 Test offline flow: disable network → record attendance → re-enable → verify sync fires and server receives records

### MANUAL GATE (STOP)

> ⛔ **HALT EXECUTION.** Instruct the user to:
> 1. Open DevTools → throttle to "Offline"
> 2. Record 2–3 attendance entries → confirm "Queued" indicator
> 3. Restore network → verify records sync to server
> 4. Check database → confirm records persisted
> 
> **Wait for explicit user confirmation before proceeding to Phase 6.**

---

## Phase 6: Teacher Content Generation — Lesson Plans

**Goal**: Implement Content Generator Subagent for lesson plan creation with vector context retrieval.

**Independent Test**: Teacher uploads a curriculum topic, agent retrieves vector context from Qdrant, generates a structured lesson plan with rubric.

### Backend Content Agent

- [ ] T035 [US2] Create `backend/src/agents/content_generator.py` — LangChain agent with tools: `search_vector_context(topic)`, `generate_lesson_plan(topic, grade_level, duration)`
- [ ] T036 [US2] Create `backend/src/agents/grading_agent.py` — LangChain agent with tools: `evaluate_submission(text, rubric)` returning score (0–100) + feedback text
- [ ] T037 [US2] Create `backend/src/api/v1/content.py` — POST `/v1/content/lesson-plan` (body: `{ topic, grade_level, duration }`) → calls Content Generator → returns structured lesson plan JSON
- [ ] T038 Register content router in `backend/src/main.py` under `/v1/content` prefix
- [ ] T039 Add `LessonPlanRequest` / `LessonPlanResponse` Pydantic schemas to `backend/src/api/v1/schemas.py`

### Frontend Lesson Plan UI

- [ ] T040 [US2] Create `frontend/src/components/content/LessonPlanGenerator.tsx` — modal with topic input, grade selector, duration → calls POST `/v1/content/lesson-plan` → renders generated plan with copy/export buttons
- [ ] T041 [US2] Integrate `LessonPlanGenerator` into `frontend/src/app/[locale]/dashboard/teacher/attendance/page.tsx` or create dedicated teacher tools page

### MANUAL GATE (STOP)

> ⛔ **HALT EXECUTION.** Instruct the user to:
> 1. Navigate to teacher tools → open Lesson Plan Generator
> 2. Enter "Introduction to Algebra, Class 8, 45 min" → submit
> 3. Verify structured lesson plan renders with objectives, activities, rubric
> 
> **Wait for explicit user confirmation before proceeding to Phase 7.**

---

## Phase 7: Production Beta Bake

**Goal**: Prepare for live deployment with Docker, security hardening, and PWA production caching.

### Dockerfile Creation

- [x] T042 [P] Create `frontend/Dockerfile` — multi-stage build: (1) `node:20-alpine` with `npm ci` + `npm run build`, (2) slim runtime with `npm start -- -p 3000`, expose 3000, healthcheck on `/`
- [x] T043 [P] Create `docker-compose.prod.yml` — production compose with: PostgreSQL (persistent volume), Redis (password-protected), Qdrant, Backend (gunicorn workers), Frontend (standalone), all secrets via `.env`, no dev reload flags

### Security Hardening

- [x] T044 Audit `backend/src/api/v1/` — verify CORS origins restricted to production domain (not `*`), JWT expiry set (30 min access, 7 day refresh), password hashing uses Argon2/bcrypt (not test_hash)
- [x] T045 Audit `frontend/.env*` — verify no secrets committed, `NEXT_PUBLIC_API_URL` set from environment at runtime, `.gitignore` excludes `.env.local`
- [x] T046 Verify `docker-compose.yml` and `docker-compose.prod.yml` do NOT expose database ports to host in production (remove `ports:` mapping, use internal networks only)

### PWA Production

- [x] T047 Re-enable `next-pwa` in `frontend/next.config.mjs` for production: register service worker, cache static assets, precache dashboard routes
- [x] T048 Test PWA installability: `chrome://installability` passes, manifest.json has icons, offline fallback page works

### MANUAL GATE (STOP)

> ⛔ **HALT EXECUTION.** Instruct the user to:
> 1. Run `docker compose -f docker-compose.prod.yml up -d`
> 2. Verify all containers healthy
> 3. Open production frontend → verify full functionality
> 4. Run security scan (e.g., `npx audit` for npm, `uv pip check` for Python)
> 
> **Wait for explicit user confirmation. This is the final phase.**

---

## Phase N: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T049 [P] Update `specs/003-asms-core-spec/quickstart.md` with final production deployment instructions
- [ ] T050 [P] Add error boundary components to `frontend/src/components/` — `ErrorBoundary.tsx` for graceful React error handling, `NotFoundPage.tsx` for 404 routes
- [ ] T051 Add loading skeletons to all dashboard pages (Principal, Attendance, Finance, Students, Academics, Settings) using `<SkeletonCard />` shared component
- [ ] T052 [P] Add Urdu translations to `frontend/messages/ur.json` for all new UI strings (finance table, student directory, settings labels)
- [ ] T053 Performance audit: verify <200ms p95 on all API endpoints (use `curl -w '%{time_total}'`), optimize slow queries with database indexes
- [ ] T054 Run full production build: `cd frontend && npm run build` → 0 errors, 0 warnings, all routes generate

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Attendance Wiring)**: No dependencies — Foundation already complete
- **Phase 2 (Finance)**: Depends on Phase 1 (shared `api.ts` patterns established)
- **Phase 3 (Students)**: Depends on Phase 2 (new backend API, follows established patterns)
- **Phase 4 (Analytics)**: Depends on Phase 1 (attendance data needed for stats)
- **Phase 5 (Offline PWA)**: Depends on Phase 1 (attendance endpoints must be verified first)
- **Phase 6 (Content Gen)**: Depends on Phase 3 (student data needed for lesson context)
- **Phase 7 (Production)**: Depends on ALL previous phases complete
- **Phase N (Polish)**: Depends on Phase 7 complete

### User Story Dependencies

- **US1 (Principal Dashboard, P1)**: Phases 1, 2, 4 — provides analytics + finance integration
- **US2 (Content Generation, P1)**: Phase 6 — lesson plans + grading agent
- **US3 (Student Directory, P2)**: Phase 3 — backend API + searchable frontend
- **US4 (Offline Attendance, P1)**: Phases 1, 5 — verified endpoints + PWA sync

### Within Each Phase

- Backend verification/creation BEFORE frontend wiring
- API functions in `api.ts` BEFORE UI component updates
- Manual gate AFTER each phase complete

### Parallel Opportunities

```bash
# Phase 1: Backend verification tasks can run in parallel
T001 (inspect GET endpoint) + T002 (inspect POST endpoint) + T003 (inspect sync)

# Phase 3: Backend student API tasks can run in parallel
T016 (GET /students) + T017 (GET /students/{id}) + T019 (Pydantic schema)

# Phase 7: Dockerfile tasks can run in parallel
T042 (frontend Dockerfile) + T043 (prod compose)

# Phase N: Polish tasks can run in parallel
T049 (quickstart) + T050 (error boundaries) + T052 (Urdu translations)
```

---

## Implementation Strategy

### MVP First (Through Phase 1)

1. Complete Phase 1: Attendance Room — Real Data Wiring
2. **STOP and VALIDATE**: User tests attendance toggle in browser
3. If approved → proceed to Phase 2

### Incremental Delivery

1. Phase 1 → Attendance works with real data → MVP delivered
2. Phase 2 → Finance ledger + HITL → Value add
3. Phase 3 → Student search → Value add
4. Phase 4 → Real KPIs + AI analytics → Core differentiator
5. Phase 5 → Offline PWA → Resilience
6. Phase 6 → Lesson plans → Teacher productivity
7. Phase 7 → Production ready → Beta launch
8. Phase N → Polish → Beta polish

### Manual Gate Protocol

Every phase ends with a **MANUAL GATE (STOP)**. The AI agent MUST:
1. Halt all further task execution
2. Instruct the user on specific browser actions to test
3. Wait for explicit confirmation ("✅ Phase X approved" or similar)
4. Only then proceed to the next phase

**No phase may be skipped. No gate may be bypassed without user consent.**

---

## Notes

- [P] tasks = different files, no dependencies on incomplete tasks
- [Story] label maps task to specific user story for traceability
- Each phase is independently completable and testable
- Commit after each task or logical group
- MANUAL GATE is a hard stop — do not proceed without user approval
- Avoid: vague tasks, same file conflicts, cross-phase dependencies that break independence
- Total tasks: **54** across **8 phases** (1 active sprint + 6 feature phases + 1 production + 1 polish)
- MVP scope (Phase 1 only): **8 tasks** — delivers functional attendance tracking with real data
