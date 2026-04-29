---
id: 002
title: Design ASMS Core Multi-Agent Orchestration Architecture
stage: plan
date: 2026-04-04
surface: agent
model: gemini-2.0-pro-exp
feature: 003-asms-core-spec
branch: 003-asms-core-spec
user: waterprooffish99
command: /sp.plan
labels: ["plan", "architecture", "orchestration", "HITL", "uv"]
links:
  spec: specs/003-asms-core-spec/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/003-asms-core-spec/plan.md (created)
  - specs/003-asms-core-spec/research.md (created)
  - specs/003-asms-core-spec/data-model.md (created)
  - specs/003-asms-core-spec/quickstart.md (created)
  - specs/003-asms-core-spec/contracts/api.yaml (created)
tests:
  - N/A (Planning phase)
---

## Prompt

```text
/sp.plan # 🗺️ ASMS Implementation Plan

**⚠️ SENIOR ARCHITECT DIRECTIVE FOR EXECUTION:**
*This roadmap dictates a "Skills-First" approach. The executing AI must not attempt to build Agent logic in Phases 1 or 2. The foundation must consist of strictly deterministic, idempotent APIs built using stable `uv` environments. Only when the toolset is complete will the Intelligence Layer (Phase 3) be activated.*

---

## Phase 1: Foundation, Infrastructure & The "Local-First" Shell
*Focus: Setting up the unshakeable architecture and resolving all dependencies safely.*

- **1.1 Infrastructure Setup:** Initialize the backend using `uv init`. Resolve and pin LTS versions of FastAPI, SQLAlchemy, and Uvicorn. Initialize Next.js with `next-pwa`.
- **1.2 Bilingual Shell:** Configure Next.js internationalization (i18n) for English and Urdu. Set up TailwindCSS with strict Right-to-Left (RTL) plugins.
- **1.3 Fail-Fast Boot Sequence:** Write the startup scripts that validate all `.env` variables (Database URLs, API keys). The server must refuse to boot if these are missing.
- **1.4 Security & Auth:** Implement JWT generation/validation. Establish the multi-tenant architecture and Role-Based Access Control (RBAC) middleware for all 6 core roles.
- **1.5 Database Priming:** Connect PostgreSQL (Relational), Redis (Queues), and Qdrant (Vector). Ensure all initial migration scripts are idempotent.

---

## Phase 2: Core Deterministic Tools (Building the AI's "Skills")
*Focus: Building the standard CRUD APIs and Offline Sync mechanisms that the AI will eventually call.*

- **2.1 Offline-First Attendance:** Implement IndexedDB local storage on the frontend for attendance. Build the conflict-free sync logic (CRDTs) to push batched data to the backend when the connection restores.
- **2.2 Academic Core:** Build the database schemas and REST APIs for Students, Parents, Teachers, and Timetables. 
- **2.3 Finance & Ledgers:** Build the fee models, payment tracking, and automated PDF challan generation APIs.
- **2.4 HITL Integration (Human-in-the-Loop):** Build the Admin Approval Dashboard UI. This is where critical actions (like applying late fees or disciplinary actions) will be queued for human review.
- **2.5 Tool Registry Documentation:** Ensure all built APIs are strictly typed with Pydantic/Zod and documented with OpenAPI so the Subagents can read their capabilities.

---

## Phase 3: Intelligence Awakening & Orchestration
*Focus: Deploying the Agent Router and the frontline autonomous features.*

- **3.1 Vector Ingestion:** Feed school policies, curriculum standards, and rules into the Qdrant Vector database.
- **3.2 The Supervisor Agent:** Build the routing logic using Gemini/Qwen. This agent will analyze incoming prompts and route them to the appropriate Subagent or Skill.
- **3.3 Parent Support Subagent:** Deploy the bilingual (Urdu/English) 24/7 support bot via WhatsApp API and the frontend app.
- **3.4 Anomaly Detection Subagent:** Set up background cron jobs (via Redis) where the AI scans for fee defaults or sudden attendance drops, queuing alerts for Principal approval (HITL).

---

## Phase 4: Advanced Subagents & Scale
*Focus: Automating heavy academic and administrative workloads.*

- **4.1 Teacher Co-Pilot Subagent:** Connect the AI to the LMS module to generate MCQs, lesson plans, and assignment rubrics based on the vectorized curriculum.
- **4.2 Automated Grading:** Implement the Subagent responsible for evaluating subjective text answers against the generated rubrics.
- **4.3 HR & Payroll Automation:** Link the staff attendance system to the ledger module to automate salary calculations, tax deductions, and leave tracking.
- **4.4 Graceful Degradation Testing:** Force API/LLM timeouts to ensure the UI falls back to manual data entry without crashing.

---

## Phase 5: Observability, Security & Deployment
*Focus: Hardening the system for production and monitoring costs.*

- **5.1 AI Tracing & Telemetry:** Integrate tools (e.g., Langfuse or Phoenix) to monitor LLM token usage, execution latency, and hallucination rates.
- **5.2 Prompt Security:** Implement strict input sanitization to block prompt injection attacks from students attempting to manipulate the grading Subagents.
- **5.3 Containerization:** Write optimized Dockerfiles for the Next.js frontend, FastAPI backend, and Redis background workers. Create a `docker-compose.yml` for unified deployment.
- **5.4 Performance Tuning:** Optimize PostgreSQL queries and compress the offline-sync packet sizes for low-bandwidth mobile networks.
```

## Response snapshot

Completed the implementation planning for the ASMS Core Multi-Agent Orchestration Architecture. Established a "Skills-First" technical roadmap across 5 phases, focusing on a robust FastAPI backend (uv) and Next.js PWA frontend. Generated complete design artifacts: `research.md` (tech rationale), `data-model.md` (multi-tenant schema), `quickstart.md` (verification steps), and `contracts/api.yaml` (Skill definitions). Confirmed compliance with the ASMS Constitution v2.0.0.

## Outcome

- ✅ Impact: Architectural foundation established with clear separation between deterministic "Skills" and the "Intelligence Layer".
- 🧪 Tests: N/A (Planning phase)
- 📁 Files: `specs/003-asms-core-spec/plan.md`, `research.md`, `data-model.md`, `quickstart.md`, `contracts/api.yaml`
- 🔁 Next prompts: Ready for `/sp.tasks` to generate the testable implementation task list.
- 🧠 Reflection: Adhering to the "Pro Moves" engineering directives (uv, Skill-first) ensures a maintainable and safe AI-native application.

## Evaluation notes (flywheel)

- Failure modes observed: None.
- Graders run and results (PASS/FAIL): N/A.
- Prompt variant (if applicable): N/A.
- Next experiment (smallest change to try): Transition to task generation.
