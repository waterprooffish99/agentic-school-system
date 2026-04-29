---
id: 0030
title: asms-core-task-breakdown
stage: tasks
date: 2026-04-10
surface: agent
model: qwen-max
feature: 003-asms-core-spec
branch: 003-asms-core-spec
user: waterprooffish99
command: /sp.tasks
labels: ["task-generation","implementation","agile","SaaS","EdTech"]
links:
  spec: specs/003-asms-core-spec/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/003-asms-core-spec/tasks.md
 - specs/003-asms-core-spec/plan.md
 - specs/003-asms-core-spec/spec.md
 - specs/003-asms-core-spec/data-model.md
 - specs/003-asms-core-spec/contracts/api-contracts.md
tests:
 - Format validation: All 54 tasks follow `- [ ] T### [P?] [US#] path` format
 - Completeness: Each user story (US1–US4) has backend + frontend + integration tasks
 - Manual gates: 7 STOP gates enforced (one per phase)
---

## Prompt

/sp.tasks — Generate actionable, dependency-ordered tasks.md for ASMS Core Multi-Agent Orchestration Architecture. Organize by user story (US1: Principal Dashboard P1, US2: Content Generation P1, US3: Student Directory P2, US4: Offline Attendance P1). Include manual gates after each phase. Foundation is already COMPLETED — focus on remaining work: real data wiring, offline PWA, content generation, production bake.

## Response snapshot

Generated tasks.md with 54 tasks across 8 phases:
- Phase 1: Attendance Room — Real Data Wiring (8 tasks, MVP scope)
- Phase 2: Finance Room — Ledger Integration (7 tasks)
- Phase 3: Student Directory — Backend API + Search (6 tasks, includes new backend API)
- Phase 4: Principal Analytics — Real KPI Data (8 tasks, includes new stats endpoint)
- Phase 5: Offline Attendance — PWA Activation (5 tasks, Dexie.js + service worker)
- Phase 6: Teacher Content Generation — Lesson Plans (7 tasks, new Content/Grading agents)
- Phase 7: Production Beta Bake (7 tasks, Dockerfile, security, PWA)
- Phase N: Polish & Cross-Cutting (6 tasks)

Each phase ends with a MANUAL GATE (STOP) requiring explicit user confirmation. Parallel opportunities identified for backend verification tasks, Dockerfile creation, and polish tasks.

## Outcome

- ✅ Impact: Complete, executable task list for ASMS implementation — every task has file path, dependency info, and clear acceptance criteria
- 🧪 Tests: Format validated — all 54 tasks follow strict `- [ ] T### [P?] [US#] path` checklist format
- 📁 Files: tasks.md generated (1 spec artifact updated)
- 🔁 Next prompts: /sp.implement (begin Phase 1 implementation), /sp.analyze (consistency check)
- 🧠 Reflection: Task organization by user story enables independent delivery — US4 (offline attendance) can ship as MVP in Phase 1 alone. Manual gates prevent runaway generation. Parallel opportunities (T001+T002+T003, T016+T017+T019, T042+T043) maximize efficiency.

## Evaluation notes (flywheel)

- Failure modes observed: None — clean generation from complete plan/research/data-model artifacts
- Graders run and results (PASS/FAIL): Format validation PASS — all checkboxes, IDs, story labels, file paths present
- Prompt variant (if applicable): Standard /sp.tasks with user-provided task context
- Next experiment (smallest change to try): Begin /sp.implement on Phase 1 (Attendance Room)
