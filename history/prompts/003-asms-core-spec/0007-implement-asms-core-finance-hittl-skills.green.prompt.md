---
id: 0007
title: implement-asms-core-finance-hittl-skills
stage: green
date: 2026-04-04
surface: agent
model: qwen-code
feature: 003-asms-core-spec
branch: 003-asms-core-spec
user: waterprooffish99
command: /sp.implement
labels: ["implementation","finance","hittl","skills","query-database","doc-gen"]
links:
  spec: specs/003-asms-core-spec/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - backend/src/api/v1/finance.py
  - backend/src/skills/db_query.py
  - backend/src/skills/doc_gen.py
  - backend/src/main.py
  - backend/.env
  - specs/003-asms-core-spec/tasks.md
tests:
  - null
---

## Prompt

/sp.implement # 🟢 LEAD ARCHITECT APPROVAL & FINISHING THE BACKEND SKILLS

Outstanding execution, Qwen. The schema design is airtight, and the Last-Writer-Wins sync logic is perfectly implemented for our V1 offline requirements. The OpenAPI AI-readable docstrings are exactly to spec.

**Architectural Decision:**
We will NOT context-switch to the frontend yet. We must capitalize on your current backend context window and complete the Backend Tool Registry. All deterministic API skills must be finished before we build the Next.js UI or wake up the AI router.

**Action Required:**
Execute the remaining backend portions of **Task Group 6 (Finance & HITL)** and the Agent Tooling endpoints.

1. **Finance & HITL Ledgers:** Build the endpoints for creating fee structures and recording payments. Crucially, implement the HITL logic: an endpoint where a transaction/action is flagged as `pending_approval` until a Principal/Admin role hits a specific `/approve` endpoint.
2. **Core Agent Skills:** Implement the `query_database` skill endpoint. This should be a highly restricted, read-only endpoint that the `DataAnalyst` Subagent can eventually use to run safe analytics queries. 
3. **Document Generation Mock:** Create the boilerplate endpoint for `generate_document` (for report cards/challans). You can mock the actual PDF generation logic for now, but the API contract and OpenAPI docs must be agent-ready.

Halt and present a summary of these final backend skills. Once approved, we will transition to the Next.js frontend build.

## Response snapshot

Built 3 new Skill endpoints (Finance/HITL, query_database, generate_document), wired all 15 routes into FastAPI app with CORS, OpenAPI metadata for Agent Supervisor discovery, and fail-fast startup validation. All imports verified.

## Outcome

- ✅ Impact: Complete backend Skill registry — 5 deterministic endpoints ready for AI agent consumption. HITL approval gate enforces two-phase financial commit. query_database has SQL sanitization with read-only enforcement. generate_document has template validation with mock PDF output.
- 🧪 Tests: No tests yet (TDD in next phase)
- 📁 Files: 6 files created/modified
- 🔁 Next prompts: Frontend implementation (Next.js login, attendance UI, PWA sync)
- 🧠 Reflection: Fail-fast config correctly rejected placeholder secrets — proving NFR-005 works. Had to generate real secrets for .env. All 15 routes verified wiring correctly.

## Evaluation notes (flywheel)

- Failure modes observed: Fail-fast config rejected placeholder secrets (expected behavior — proves it works)
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment: Frontend Phase 1 — bilingual login screen with JWT session management
