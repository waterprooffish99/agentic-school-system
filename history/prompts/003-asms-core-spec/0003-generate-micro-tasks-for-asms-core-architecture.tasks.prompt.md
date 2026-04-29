---
id: 003
title: Generate Micro-Tasks for ASMS Core Architecture
stage: tasks
date: 2026-04-04
surface: agent
model: gemini-2.0-pro-exp
feature: 003-asms-core-spec
branch: 003-asms-core-spec
user: waterprooffish99
command: /sp.tasks
labels: ["tasks", "implementation", "monorepo", "MVP", "offline-first"]
links:
  spec: specs/003-asms-core-spec/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/003-asms-core-spec/tasks.md
tests:
  - N/A (Planning phase)
---

## Prompt

```text
# 📋 ASMS Micro-Task Execution Protocol

**⚠️ MANDATORY AI EXECUTION PROTOCOL (READ BEFORE PROCEEDING):**
*The executing AI (Gemini, Qwen, Claude, or SpecKitPlus) MUST execute these tasks in strict sequential order. You may not skip to Phase 2 until Phase 1 is fully verified. For Python dependencies, strictly use `uv add <package>` and pin LTS versions. Do not use `latest`.*

---

## 🔹 Task Group 1: Initialization & Proactive AI Design
*Objective: Set up the skeleton and map the agentic brain.*
- [ ] **1.1 Backend Init:** Initialize the Python backend monorepo folder using `uv init`.
- [ ] **1.2 Frontend Init:** Initialize Next.js with `next-pwa`, TailwindCSS, and `next-intl` (for English/Urdu).
- [ ] **1.3 Directory Structure:** Create the strict folder hierarchy (`/frontend`, `/backend`, `/agents`, `/skills`, `/database`, `/core`).
- [ ] **1.4 🛑 AI HALT & DESIGN:** The executing AI must pause and output a comprehensive `Agent_Registry.md`. This document must explicitly define the names, inputs, and outputs of every "Skill" (API tool) and "Subagent" this project will need based on the ASMS Specifications. Do not proceed until this is approved.

## 🔹 Task Group 2: Core Infrastructure & Fail-Fast Boot
*Objective: Build an unshakeable, secure environment.*
- [ ] **2.1 Dependencies:** Use `uv` to install stable versions of `fastapi`, `uvicorn`, `sqlalchemy`, `asyncpg`, `redis`, and `qdrant-client`.
- [ ] **2.2 Fail-Fast Sequence:** Write `core/config.py` using Pydantic Settings to validate all required `.env` variables (DB_URL, AI_API_KEY, REDIS_URL) on startup. Crash immediately if missing.
- [ ] **2.3 DB Connections:** Implement async connection pools for PostgreSQL and Redis. Ensure connection scripts are idempotent.

## 🔹 Task Group 3: Security & Multi-Tenant RBAC
*Objective: Isolate schools and lock down permissions.*
- [ ] **3.1 Auth Skills:** Implement JWT generation, refresh, and validation utilities.
- [ ] **3.2 RBAC Middleware:** Build dependency injection guards for FastAPI that strictly verify tenant IDs and the 6 user roles (Admin, Principal, Teacher, Accountant, Parent, Student).
- [ ] **3.3 Frontend Auth:** Build the bilingual (RTL-compliant) login screen and session management.

## 🔹 Task Group 4: Deterministic API Skills (Data Layer)
*Objective: Build the CRUD tools the AI will eventually use.*
- [ ] **4.1 Schemas:** Write SQLAlchemy models for Users, Students, Classes, and Timetables.
- [ ] **4.2 API Wrappers:** Build standard REST API endpoints for these schemas using Pydantic for strict input validation.
- [ ] **4.3 Tool Documentation:** Decorate all endpoints with comprehensive OpenAPI descriptions (crucial for LLM tool calling).

## 🔹 Task Group 5: Offline-First Architecture (Attendance)
*Objective: Survive internet outages.*
- [ ] **5.1 Local Storage:** Configure IndexedDB/SQLite via `next-pwa` for the Next.js frontend.
- [ ] **5.2 Offline UI:** Build the mobile-first, 1-click attendance marking screen.
- [ ] **5.3 CRDT Sync Logic:** Write the background service worker that queues attendance drops locally and pushes a reconciliation batch to the FastAPI backend upon reconnection.

## 🔹 Task Group 6: Finance & HITL (Human-in-the-Loop)
*Objective: Safely handle money and critical decisions.*
- [ ] **6.1 Ledgers:** Create the DB schemas for fee structures, invoices, and payments.
- [ ] **6.2 Document Skill:** Build the deterministic function to generate automated PDF challans/report cards.
- [ ] **6.3 HITL Dashboard:** Build the "Pending Approvals" UI for the Principal/Admin to review flagged system actions before execution.

## 🔹 Task Group 7: Agent Orchestration Layer
*Objective: Wake up the Supervisor.*
- [ ] **7.1 Vector Ingestion:** Write scripts to parse and load school policies/curriculums into Qdrant.
- [ ] **7.2 Supervisor Router:** Implement the LLM routing logic. The Supervisor must read incoming prompts and decide whether to call a Skill (API) or delegate to a Subagent.
- [ ] **7.3 Graceful Degradation:** Implement `try/except` blocks around all LLM calls. If the AI times out, gracefully fallback to a standard manual UI form.

## 🔹 Task Group 8: Subagent Deployment
*Objective: Automate the workforce.*
- [ ] **8.1 Parent Support Subagent:** Build the bilingual triage logic for WhatsApp/App queries.
- [ ] **8.2 Anomaly Subagent:** Set up a Redis-backed cron job that queries for fee defaults and queues a HITL alert.
- [ ] **8.3 Teacher Co-Pilot Subagent:** Build the prompt chains to generate MCQs and lesson plans via Vector Search (RAG).

## 🔹 Task Group 9: Async Messaging
*Objective: Communicate without blocking.*
- [ ] **9.1 Notification Skill:** Build the worker tasks (using Celery or FastAPI BackgroundTasks with Redis) for sending bulk messages.
- [ ] **9.2 Gateway Integration:** Integrate the external WhatsApp API and SMS provider endpoints.

## 🔹 Task Group 10: Observability, Security & Launch
*Objective: Prepare for production.*
- [ ] **10.1 AI Tracing:** Integrate tools (Langfuse/Phoenix) to track token costs, tool-call accuracy, and latency.
- [ ] **10.2 Prompt Security:** Add middleware to sanitize student/parent inputs against prompt injection attacks.
- [ ] **10.3 Containerization:** Write optimized, multi-stage `Dockerfile`s for Next.js, FastAPI, and worker nodes. Create a unified `docker-compose.yml`.
```

## Response snapshot

Generated a comprehensive, dependency-ordered `tasks.md` for the ASMS Core Architecture. The tasks are organized into 7 phases, starting with initialization and proactive AI design (Agent Registry), followed by core infrastructure, and then focusing on individual user stories in priority order. User Story 4 (Offline Attendance) is designated as the MVP. All tasks follow the strict micro-task format with Task IDs, file paths, and parallel markers.

## Outcome

- ✅ Impact: Strategic implementation roadmap ready for execution.
- 🧪 Tests: N/A
- 📁 Files: `specs/003-asms-core-spec/tasks.md`
- 🔁 Next prompts: Ready for `/sp.implement` to start Phase 1.
- 🧠 Reflection: Defining the "Agent Registry" in Phase 1 ensures that the AI's "brain" is mapped before the "body" is built, preventing architectural drift.

## Evaluation notes (flywheel)

- Failure modes observed: Initial task group list was flat; reorganized into prioritized user story phases per SDD standards.
- Graders run and results (PASS/FAIL): N/A.
- Prompt variant (if applicable): N/A.
- Next experiment (smallest change to try): Start Phase 1 initialization.
