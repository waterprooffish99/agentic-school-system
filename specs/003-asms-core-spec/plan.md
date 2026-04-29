# Implementation Plan: ASMS Core Multi-Agent Orchestration Architecture

**Branch**: `003-asms-core-spec` | **Date**: 2026-04-10 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/003-asms-core-spec/spec.md`

## Summary

This plan defines the architecture for the Agentic School Management System (ASMS) — a multi-tenant, AI-powered SaaS platform. The system uses a Supervisor-Worker agent model to provide natural language interfaces for school operations (attendance queries, fee tracking, lesson planning) with offline-first PWA support and bilingual (EN/UR) RTL UI. The Foundation module (Auth, JWT, Multi-tenancy, Dashboard Shell, AI Chat) is **COMPLETED**. This plan covers Phases 1–5: Attendance Engine, Finance & Fees, Student Directory, Academics, and Beta Polish.

## Technical Context

**Language/Version**: Python 3.12 (backend), TypeScript 5 (frontend)
**Primary Dependencies**: FastAPI, SQLAlchemy, Pydantic, LangChain (AI), Next.js 14 App Router, Tailwind CSS v3, Recharts
**Storage**: PostgreSQL (primary relational), Redis (caching/sessions), Qdrant (AI vector store), IndexedDB (PWA offline)
**Testing**: pytest + pytest-asyncio (backend), Jest/Playwright (frontend — TBD)
**Target Platform**: Linux server (Docker Compose) + Web browser (PWA, Chrome/Edge/Safari/Firefox)
**Project Type**: Web application (frontend + backend)
**Performance Goals**: <200ms p95 API response, <2s agent response for cached queries, <5s for database-querying agents
**Constraints**: Offline-capable PWA (IndexedDB sync), HITL gates on all financial/grading writes, multi-tenant isolation via JWT `tenant_id`, strict RBAC
**Scale/Scope**: MVP targeting 5–10 beta schools (~500–2000 students total), multi-tenant architecture

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Notes |
|------|--------|-------|
| Multi-Agent Orchestration (FR-001) | ✅ PASS | Supervisor-Worker model implemented with skill-bounded subagents |
| Skill Registry (FR-002) | ✅ PASS | API endpoints as agent-callable skills (`query_database`, etc.) |
| Bilingual RTL (FR-003, NFR-004) | ✅ PASS | `next-intl` + `[locale]` routing + `dir="rtl"` for Urdu |
| Offline Resilience (FR-004, NFR-003) | ✅ PASS | Dexie.js (IndexedDB) + `next-pwa` + Last-Writer-Wins sync contract |
| RBAC & Multi-tenancy (FR-005) | ✅ PASS | JWT `tenant_id` claims + middleware on every endpoint |
| HITL Write Ops (FR-006, NFR-002) | ✅ PASS | Two-phase commit for finance; `approval_status` enum enforced |
| Document Generation (FR-007) | ⚠️ DEFERRED | PDF generation scheduled for Phase 4 (Academics) |
| Fail-Fast Boot (NFR-005) | ✅ PASS | Config validation on startup, refuses to boot without critical vars |
| Pinned Dependencies (NFR-006) | ✅ PASS | `uv.lock` + Docker pinned base images |
| Observability (NFR-007) | ⚠️ DEFERRED | Langfuse integration needs API key — Phase 5 (Beta Polish) |
| Simplicity (NFR-001) | ✅ PASS | Natural language UI, zero training required |
| Infrastructure Stability (NFR-006) | ✅ PASS | Docker Compose for all infrastructure, reproducible builds |

**Post-Design Re-evaluation**: All critical gates pass. Two items deferred with clear Phase assignment and rationale — acceptable for iterative development.

## Project Structure

### Documentation (this feature)

```text
specs/003-asms-core-spec/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── api/
│   │   ├── v1/
│   │   │   ├── auth.py           # Login/logout, JWT generation
│   │   │   ├── attendance.py      # CRUD + offline sync
│   │   │   ├── finance.py         # HITL transactions
│   │   │   ├── chat.py            # AI Supervisor endpoint
│   │   │   └── schemas.py         # Pydantic request/response models
│   │   └── middleware/
│   │       └── rbac.py            # Role-based access decorators
│   ├── core/
│   │   ├── config.py              # Fail-fast env var validation
│   │   └── auth.py                # JWT parsing, TokenPayload
│   ├── models/                    # SQLAlchemy ORM models
│   ├── agents/
│   │   └── supervisor.py          # LangChain Supervisor Agent
│   ├── skills/
│   │   └── db_query.py            # Read-only SQL skill for agents
│   └── database/
│       └── session.py             # Async session management
├── scripts/
│   └── seed_db.py                 # Database seeder
└── tests/

frontend/
├── src/
│   ├── app/
│   │   └── [locale]/
│   │       ├── login/
│   │       └── dashboard/
│   │           ├── principal/     # KPI grid, HITL widget, chart
│   │           ├── attendance/    # Daily tracking table
│   │           ├── finance/       # Transaction ledger
│   │           ├── students/      # Student directory
│   │           ├── academics/     # Classes & events
│   │           └── settings/      # Account preferences
│   ├── components/
│   │   ├── dashboard/
│   │   │   ├── DashboardLayout.tsx
│   │   │   ├── PrincipalSidebar.tsx
│   │   │   ├── PrincipalTopBar.tsx
│   │   │   ├── KPIGrid.tsx
│   │   │   └── RecentActivity.tsx
│   │   ├── chat/
│   │   │   └── AIMentorChat.tsx   # Floating AI chat widget
│   │   └── hitl/
│   │       └── HITLDashboard.tsx  # Approvals widget
│   ├── providers/
│   │   └── AuthProvider.tsx       # JWT + role management
│   └── lib/
│       └── api.ts                 # API client with auth
├── messages/                      # i18n locale files (en.json, ur.json)
├── tailwind.config.ts
└── package.json

docker-compose.yml                 # PostgreSQL, Redis, Qdrant, Backend, Frontend
```

**Structure Decision**: Option 2 (Web application with separate `backend/` and `frontend/` directories). The backend serves REST APIs + agent endpoints. The frontend is a Next.js 14 App Router PWA with `[locale]` routing for bilingual support. Shared infrastructure managed via Docker Compose.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Multi-agent orchestration | Natural language queries require AI reasoning | Static dashboards can't handle ad-hoc questions |
| HITL two-phase commit | Financial writes need human oversight | Direct writes risk unauthorized transactions |
| Offline-first PWA (IndexedDB) | Teachers have unstable internet | Online-only breaks core classroom workflow |
| Vector DB (Qdrant) | Semantic search for lesson plans/RAG | Keyword search insufficient for curriculum context |
