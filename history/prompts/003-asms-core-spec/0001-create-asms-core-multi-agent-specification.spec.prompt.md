---
id: 001
title: Create ASMS Core Multi-Agent Specification
stage: spec
date: 2026-04-04
surface: agent
model: gemini-2.0-pro-exp
feature: 003-asms-core-spec
branch: 003-asms-core-spec
user: waterprooffish99
command: /sp.specify
labels: ["spec", "orchestration", "agentic", "bilingual", "offline"]
links:
  spec: specs/003-asms-core-spec/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/003-asms-core-spec/spec.md
  - specs/003-asms-core-spec/checklists/requirements.md
tests:
  - N/A (Spec phase)
---

## Prompt

```text
# 🏗️ Technical Specifications: Agentic School Management System (ASMS)
> "Smart School in Your Pocket – Simple for All, Powerful for Growth"

---

## 1. System Architecture & Overview
ASMS is a multi-tenant, modular, AI-native school management platform utilizing a **Multi-Agent Orchestration Architecture**.

- **Core Tenets:** AI-driven automation via deterministic Skills and Subagents, strict Role-Based Access Control (RBAC), Mobile-first Progressive Web App (PWA) with offline resilience, and seamless bilingual (English/Urdu) RTL UI.

---

## 2. Tech Stack & Infrastructure
- **Backend Engine:** FastAPI (Python).
- *Senior Directive:* All Python dependency management, virtual environments, and package resolution must be handled exclusively via `uv`. The executing AI must pin strictly stable, LTS versions of packages (no `latest` tags) to ensure deterministic builds.
- **Frontend:** Next.js with `next-pwa`, i18n routing for English/Urdu, and strict RTL CSS plugins via TailwindCSS.
- **Data Layer:**
  - **Relational DB:** PostgreSQL (Handles structured data: Users, Transactions, Attendance, Ledgers).
  - **Vector DB:** Qdrant (Handles unstructured data: School policies, curriculum documents, AI context memory).
  - **Cache & Message Broker:** Redis (Handles rate-limiting, session caching, and background task queues like mass SMS dispatch).
  - **Blob Storage:** AWS S3 / Cloudflare R2 (For profile pictures, assignment uploads, PDF storage).

---

## 3. User Roles & RBAC (Role-Based Access Control)
Strict isolation of data and permissions per tenant (school) and per role:
- **Super Admin:** System-wide configurations and tenant management.
- **Principal:** Full read/write access to school metrics, approvals, and staff management.
- **Teacher:** Access restricted to assigned classes, student grading, and relevant parent communications.
- **Accountant:** Isolated access to financial ledgers, fee structures, and payroll.
- **Parent/Student:** Read-only access to relevant academics, attendance, and fee status, with controlled input for communications.

---

## 4. Core Modules

### 4.1 Authentication, Security & Offline Sync
- **Auth:** JWT-based authentication with refresh token rotation and multi-tenant middleware.
- **Offline Strategy:** Local-first architecture using IndexedDB/SQLite on the client. Changes are queued locally and synced via conflict-free data types (CRDTs) or background service workers upon reconnection.

### 4.2 Student, Academic & Operations
- Unified student profiles (Demographics, Medical, Academic, Disciplinary).
- Grading engine with dynamic schema (supports various curriculum standards).
- Automated, digitally signed PDF report card generation.
- Biometric/RFID integration capabilities + 1-click mobile attendance.
- **Timetable Engine:** Constraint satisfaction algorithm to eliminate teacher/room scheduling conflicts.

### 4.3 Finance, HR & Communications
- Automated fee challan generation, integrated payment gateways, and ledger reconciliation.
- Staff attendance-to-payroll pipeline with automated tax/deduction calculations.
- Omnichannel event-driven notifications (In-app Push, WhatsApp API, SMS).
- Native lightweight LMS for video delivery, assignment submission, and auto-grading.

---

## 5. Multi-Agent Orchestration Layer
The AI layer operates on a Supervisor-Worker model. Agents do not execute raw code; they dynamically call predefined, deterministic API functions known as **Skills**.

### 5.1 System Skills (Tool Registry)
APIs built specifically for Agent consumption, strictly enforcing tenant isolation:
- `query_database(sql_query)`: Safe, read-only structured data extraction.
- `search_vector_context(query)`: Queries Qdrant for policies or curriculum info.
- `generate_document(template_id, data)`: Creates PDFs (report cards, challans).
- `trigger_notification(user_id, channel, message)`: Dispatches WhatsApp/SMS via Redis queue.
- `update_record(table, id, payload)`: Secure write operations queued for HITL (Human-in-the-Loop) approval.

### 5.2 Core Agents & Subagents
AI Agents act as supervisors, routing tasks to specialized Subagents. *Executing AI must proactively define and build these before writing core application logic.*
- **A. The Principal/Admin Supervisor Agent**
  - *Data Analyst Subagent:* Translates natural language into safe SQL/vector queries for dashboard reporting.
  - *Anomaly Subagent:* Cron-based monitor that detects attendance drops or fee defaults, automatically queuing HITL alerts.
- **B. The Teacher Co-Pilot Agent**
  - *Content Generator Subagent:* Creates MCQs, lesson plans, and assignment rubrics based on embedded curriculum guidelines.
  - *Grading Subagent:* Evaluates subjective textual answers against rubrics and extracts scores.
- **C. The Parent/Student Support Agent (Bilingual)**
  - *Triage Subagent:* Determines if a WhatsApp/In-app query is informational (fees/attendance) or requires human teacher escalation.
  - *Translation Subagent:* Ensures native, culturally appropriate Urdu/English transitions in real-time.

---

## 6. API & Integration Layer
- **REST/GraphQL API:** Versioned endpoints for all modular services.
- **WebSockets:** Real-time bidirectional communication for the chat system and live dashboard updates.
- **Webhooks:** For third-party event listeners (e.g., successful payment callbacks via Stripe/Local Banks).

---

## 7. Non-Functional Requirements (NFRs) & Observability
- **Fail-Fast Boot Sequence:** The system must strictly validate all required environment variables on server startup. It will not boot if a crucial API key or DB URL is missing.
- **AI Tracing:** Use tools (e.g., Langfuse or Phoenix) to monitor agent steps, token usage, and hallucination rates.
- **Graceful Degradation:** If an external API or LLM provider times out, the system must catch the error, log it, and fall back to a standard manual UI workflow without crashing the user app.
- **Security & Idempotency:** End-to-end encryption for chat, strict input sanitization to prevent prompt injection attacks, and ensuring all DB migrations/webhooks can run safely multiple times without duplication.
```

## Response snapshot

Created a technology-agnostic feature specification for the ASMS Core Multi-Agent Orchestration Architecture. The spec covers multi-agent orchestration, offline resilience, bilingual support (Urdu/English), and HITL (Human-in-the-Loop) write operations. Defined 4 primary user stories (Principal Dashboard, Teacher Co-Pilot, Parent Support, Offline Attendance) and detailed functional/non-functional requirements. Validated the spec against a quality checklist.

## Outcome

- ✅ Impact: Established clear architectural boundaries and user journeys for the ASMS core.
- 🧪 Tests: N/A (Spec phase)
- 📁 Files: `specs/003-asms-core-spec/spec.md`, `specs/003-asms-core-spec/checklists/requirements.md`
- 🔁 Next prompts: Ready for `/sp.plan` to create the technical architecture and phase definitions.
- 🧠 Reflection: Upfront definition of "Skills" as deterministic boundaries is crucial for AI safety in this project.

## Evaluation notes (flywheel)

- Failure modes observed: Initial spec contained implementation details (PostgreSQL, Qdrant).
- Corrective actions: Refactored spec to use generic terms (Relational DB, Vector Store) while preserving the user's technical intent in the plan/tasks phase.
