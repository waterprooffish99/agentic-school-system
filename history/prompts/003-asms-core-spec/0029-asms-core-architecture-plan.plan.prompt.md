---
id: 0029
title: asms-core-architecture-plan
stage: plan
date: 2026-04-10
surface: agent
model: qwen-max
feature: 003-asms-core-spec
branch: 003-asms-core-spec
user: waterprooffish99
command: /sp.plan
labels: ["architecture","planning","multi-agent","SaaS","EdTech"]
links:
  spec: specs/003-asms-core-spec/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/003-asms-core-spec/plan.md
 - specs/003-asms-core-spec/research.md
 - specs/003-asms-core-spec/data-model.md
 - specs/003-asms-core-spec/quickstart.md
 - specs/003-asms-core-spec/contracts/api-contracts.md
 - QWEN.md
tests:
 - TypeScript type check (tsc --noEmit) — PASS
 - ESLint on new frontend files — PASS
 - Next.js production build — PASS
 - All 12 dashboard routes (EN+UR) — HTTP 200
---

## Prompt

/sp.plan # ASMS (Agentic School Management System) - Project Plan

## 1. Project Vision & Business Objective
ASMS is a premium, AI-powered multi-tenant SaaS platform for modern educational institutions. 
**Go-to-Market Strategy:** 1. Complete a robust MVP module-by-module.
2. Deploy to a select group of "Beta" schools for real-world testing.
3. Iterate rapidly based on Beta feedback.
4. Launch commercial SaaS subscription tiers.

## 2. Architectural Philosophy (The Agile Protocol)
We are employing a strict **"Room by Room" Agile Iterative approach**.
- **No Mass Generation:** AI agents are forbidden from building the entire system at once.
- **The Cycle:** Build Backend API → Build Frontend UI → Manual User E2E Test → Confirm Success → Move to Next Module.
- **Hybrid Deployment:** The heavy infrastructure (Postgres, Redis, Qdrant, FastAPI) runs via Docker. The Frontend (Next.js) runs locally (`npm run dev`) for rapid UI iteration until the final production bake.

## 3. Tech Stack (Locked)
- **Frontend:** Next.js 14 (App Router), Tailwind CSS v3 (Stable), Recharts, TypeScript.
- **Backend:** Python 3.12, FastAPI, SQLAlchemy, Pydantic.
- **Databases:** PostgreSQL (Primary), Redis (Caching/Sessions), Qdrant (AI Vector Store).
- **AI Integration:** LangChain / Custom Agent Supervisor.
- **Infrastructure:** Docker & Docker Compose.

## 4. Module Implementation Roadmap
1. **Foundation (COMPLETED):** Auth, JWT, Multi-tenancy, Principal Dashboard Shell, AI Chat Widget.
2. **Phase 1: Attendance Engine:** Daily tracking, offline-sync capabilities, AI trend analysis.
3. **Phase 2: Finance & Fees:** Ledger, fee generation, payment tracking, pending approvals (HITL).
4. **Phase 3: Student Directory:** Profiles, academic history, parent contact linking.
5. **Phase 4: Academics:** Class/Section management, lesson plan generation.
6. **Phase 5: Beta Polish & Deployment:** Production Docker bake, security audits, web hosting.

## Response snapshot

Completed the full `/sp.plan` workflow for the ASMS core architecture:
- Filled `plan.md` with concrete technical context, project structure, constitution check, and complexity tracking
- Generated `research.md` resolving 10 unknowns (offline sync strategy, HITL contract, multi-tenant isolation, bilingual RTL, charting library, session management bug fixes, deployment strategy)
- Generated `data-model.md` with 7 entities (Tenant, User, Student, ClassSection, AttendanceRecord, Transaction) including fields, validation rules, state transitions, and indexes
- Generated `contracts/api-contracts.md` documenting all REST endpoints (Auth, Chat, Attendance, Finance/HITL, Agent Skills) with request/response schemas and error codes
- Generated `quickstart.md` with complete development environment setup, seed data instructions, testing workflows, and troubleshooting guide
- Updated `QWEN.md` agent context via `update-agent-context.sh`
- Re-evaluated Constitution Check: 10/12 gates PASS, 2 DEFERRED with Phase assignments

## Outcome

- ✅ Impact: Complete architectural blueprint for ASMS — all unknowns resolved, all entities documented, all API contracts specified
- 🧪 Tests: TypeScript and ESLint pass on all new frontend files; production build successful; all 12 routes return 200
- 📁 Files: 5 planning artifacts created/updated across specs/ and history/
- 🔁 Next prompts: /sp.tasks (break plan into implementation tasks), /sp.adr (document HITL financial contract decision)
- 🧠 Reflection: The plan captures significant progress — Foundation is complete, research resolves all unknowns, data model is comprehensive. Two items (PDF generation, Langfuse) are legitimately deferred to later phases with clear rationale.

## Evaluation notes (flywheel)

- Failure modes observed: Build initially failed due to unused imports in new page files (clsx, useState, Mail) — fixed before completion. Pre-existing LanguageToggle.tsx lint error also fixed.
- Graders run and results (PASS/FAIL): tsc --noEmit PASS, ESLint PASS, next build PASS, route verification PASS
- Prompt variant (if applicable): Standard /sp.plan workflow
- Next experiment (smallest change to try): Run /sp.tasks to generate actionable task list from this plan
