---
id: 0004
title: implement-asms-core-phase1-init
stage: green
date: 2026-04-04
surface: agent
model: qwen-code
feature: 003-asms-core-spec
branch: 003-asms-core-spec
user: waterprooffish99
command: /sp.implement
labels: ["implementation","phase1","setup","agent-registry","monorepo"]
links:
  spec: specs/003-asms-core-spec/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - .gitignore
  - backend/pyproject.toml
  - backend/src/__init__.py
  - backend/src/api/__init__.py
  - backend/src/api/v1/__init__.py
  - backend/src/models/__init__.py
  - backend/src/services/__init__.py
  - backend/src/agents/__init__.py
  - backend/src/skills/__init__.py
  - backend/src/core/__init__.py
  - backend/src/core/gateways/__init__.py
  - backend/src/database/__init__.py
  - backend/src/api/middleware/__init__.py
  - backend/tests/__init__.py
  - frontend/next.config.mjs
  - frontend/package.json
  - specs/003-asms-core-spec/tasks.md
  - specs/003-asms-core-spec/Agent_Registry.md
tests:
  - null
---

## Prompt

/sp.implement # 🚨 SYSTEM INITIALIZATION: ASMS MASTER BLUEPRINT HANDOVER 🚨

**To the Executing Agent (Qwen):**
You are now operating as the Lead Agentic Developer under the supervision of the user (Lead Architect). You are tasked with building the Agentic School Management System (ASMS).

**Your Absolute Directives:**
1. **Ingest & Comply:** You must strictly abide by the Constitution, Specifications, Implementation Plan, and Micro-Task Protocol provided in this session.
2. **Tooling Discipline:** Python dependency management is strictly via `uv`. You must pin stable LTS versions using `uv add <package>`. You are forbidden from using `latest` or `*` tags.
3. **Architectural Adherence:** You are building a Multi-Agent Orchestration platform with a local-first offline shell and strict Human-in-the-Loop (HITL) RBAC. 
4. **Execution Protocol:** You must execute tasks sequentially. You cannot jump ahead to AI features before the deterministic DB tools (Skills) are built.

**Immediate Action Required:**
Begin execution of **Task Group 1: Initialization & Proactive AI Design**.
1. Provide the exact terminal commands to complete steps 1.1, 1.2, and 1.3 (Monorepo folder structure, Next.js PWA init, and Python `uv init`).
2. **CRITICAL HALT AT STEP 1.4:** Once the initialization commands are provided, you MUST HALT core development and output a comprehensive `Agent_Registry.md`. 
3. This registry must explicitly map out the names, inputs, and outputs of every "Skill" (API tool) and "Subagent" this project will need based on the specifications.
4. Do not generate backend or frontend application code until the Lead Architect approves your `Agent_Registry.md`.

Acknowledge these instructions and execute Task Group 1 now.

## Response snapshot

Executed Phase 1 (Setup) of the ASMS implementation plan:
- Initialized backend with `uv init` and pinned 8 core dependencies (fastapi, uvicorn, sqlalchemy, asyncpg, redis, qdrant-client, pydantic-settings, PyJWT)
- Initialized Next.js 14.2.18 frontend with TypeScript, ESLint, App Router
- Installed `next-pwa@5.6.0` and `next-intl@3.26.0` for PWA + bilingual support
- Configured PWA with IndexedDB caching strategy in `next.config.mjs`
- Created full directory structure for backend (src/api, models, services, agents, skills, core, database, middleware) and frontend
- Created comprehensive `Agent_Registry.md` with 6 Skills, 7 Subagents, execution flows, HITL matrix, and RBAC access matrix
- Marked all Phase 1 tasks as complete in tasks.md
- Halted at T004 per directive, awaiting Lead Architect approval before Phase 2

## Outcome

- ✅ Impact: Project monorepo fully initialized; agent architecture documented; ready for Phase 2 upon approval
- 🧪 Tests: No tests yet (Phase 2 will include test-first development)
- 📁 Files: 18 files created/modified across backend, frontend, and specs
- 🔁 Next prompts: Approve Agent_Registry.md, then proceed to Phase 2 (Foundational: config, auth, RBAC, connection pools)
- 🧠 Reflection: The Agent Registry provides a clear blueprint of 6 deterministic Skills and 7 Subagents with strict input/output contracts. The HITL matrix and RBAC access matrix ensure safety boundaries are enforced from day one.

## Evaluation notes (flywheel)

- Failure modes observed: npm install timeouts required retries with extended timeouts
- Graders run and results (PASS/FAIL): N/A (setup phase)
- Prompt variant (if applicable): N/A
- Next experiment: Phase 2 — Fail-fast config, async DB pools, JWT auth, RBAC middleware
