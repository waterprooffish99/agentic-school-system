---
id: 001
title: Create ASMS Core System Specification and Project Cleanup
stage: spec
date: 2026-04-04
surface: agent
model: gemini-2.0-pro-exp
feature: 002-asms-system-spec
branch: 002-asms-system-spec
user: waterprooffish99
command: /sp.specify
labels: ["spec", "asms", "cleanup", "core"]
links:
  spec: specs/002-asms-system-spec/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/002-asms-system-spec/spec.md (created)
  - specs/002-asms-system-spec/checklists/requirements.md (created)
  - history/prompts/ (cleaned)
  - CLAUDE.md (removed)
tests:
  - None (specification phase)
---

## Prompt

```text
# 🧠 Technical Specifications: Agentic School Management System (ASMS)
> "Smart School in Your Pocket – Simple for All, Powerful for Growth"

---

## 1. System Architecture & Overview
ASMS is a multi-tenant, modular, AI-native school management platform. It utilizes a **Multi-Agent Orchestration Model** where AI agents dynamically call deterministic system functions (Skills).

- **Core Tenets:** Role-based boundary enforcement, Agentic automation, Mobile-first Progressive Web App (PWA) capabilities for offline resilience, and bilingual (English/Urdu) RTL UI.

---

## 2. User Roles & RBAC (Role-Based Access Control)
Strict isolation of data and permissions per tenant (school) and per role:
- **Super Admin:** System-wide configurations and tenant management.
- **Principal:** Full read/write access to school metrics, approvals, and staff management.
- **Teacher:** Access restricted to assigned classes, student grading, and relevant parent communications.
- **Accountant:** Isolated access to financial ledgers, fee structures, and payroll.
- **Parent/Student:** Read-only access to relevant academics, attendance, and fee status, with controlled input for communications.

---

## 3. Core Modules

### 3.1 Authentication, Security & Offline Sync
- **Auth:** JWT-based authentication with refresh token rotation.
- **Offline Strategy:** Local-first architecture using IndexedDB/SQLite on the client. Changes are queued locally and synced via conflict-free data types (CRDTs) or background service workers upon reconnection.

### 3.2 Student & Academic Management
- Unified student profiles (Demographics, Medical, Academic, Disciplinary).
- Grading engine with dynamic schema (supports various curriculum standards).
- Automated, digitally signed PDF report card generation.

### 3.3 Operations (Attendance & Timetable)
- Biometric/RFID integration capabilities + 1-click mobile attendance.
- **AI Timetable Generator:** Constraint satisfaction algorithm (AI-assisted) to eliminate teacher/room scheduling conflicts.

### 3.4 Finance & HR (Payroll/Fees)
- Automated fee challan generation and ledger reconciliation.
- Integrated payment gateways (e.g., Stripe, local bank APIs).
- Staff attendance-to-payroll pipeline with automated tax/deduction calculations.

### 3.5 Communications & LMS
- Omnichannel event-driven notifications (In-app Push, WhatsApp API, SMS).
- Native lightweight LMS for video delivery, assignment submission, and auto-grading.

---

## 4. Multi-Agent Orchestration Layer
The AI layer operates on a Supervisor-Worker model. Agents execute tasks by calling predefined deterministic **Skills** (API functions).

### 4.1 System Skills (Tool Registry)
Agents are granted access to these skills based on their role:
- `query_database(sql_query)`: Safe, read-only data extraction.
- `generate_document(template_id, data)`: Creates PDFs (report cards, challans).
- `trigger_notification(user_id, channel, message)`: Sends WhatsApp/SMS.
- `calculate_metrics(entity, parameters)`: Math operations for fees or grades.
- `update_record(table, id, payload)`: Secure write operations requiring HITL (Human-in-the-Loop) approval.

### 4.2 Core Agents & Sub-Agents

#### **A. The Principal/Admin Supervisor Agent**
- **Role:** High-level orchestration, analytics, and policy enforcement.
- **Sub-agents:**
  - *Data Analyst Sub-agent:* Translates natural language ("Show me fee defaulters in Class 10") into safe SQL/vector queries.
  - *Anomaly Sub-agent:* Runs cron-based checks to detect drops in attendance or financial discrepancies, flagging them for human review.

#### **B. The Teacher Co-Pilot Agent**
- **Role:** Reduces administrative and academic workload.
- **Sub-agents:**
  - *Content Generator Sub-agent:* Creates MCQs, lesson plans, and assignment rubrics based on curriculum guidelines (Skills: Vector Search).
  - *Grading Sub-agent:* Evaluates subjective textual answers against rubrics and extracts scores.

#### **C. The Parent/Student Support Agent (Bilingual)**
- **Role:** Front-line 24/7 support via WhatsApp/App.
- **Sub-agents:**
  - *Triage Sub-agent:* Determines if the parent's query is informational (fees/attendance) or requires human escalation (speaking to a teacher).
  - *Translation Sub-agent:* Ensures native, culturally appropriate Urdu/English transitions.

---

## 5. Data & Storage Layer
- **Relational DB:** PostgreSQL (Handles structured data: Users, Transactions, Attendance).
- **Vector DB:** Qdrant (Handles unstructured data: School policies, curriculum documents, AI memory).
- **Cache & Message Broker:** Redis (Handles rate-limiting, session caching, and async task queues like mass SMS dispatch).
- **Blob Storage:** AWS S3 / Cloudflare R2 (For profile pictures, assignment uploads, PDF storage).

---

## 6. API & Integration Layer
- **REST/GraphQL API:** Versioned endpoints for all modular services.
- **WebSockets:** Real-time bidirectional communication for the chat system and live dashboard updates.
- **Webhooks:** For third-party event listeners (e.g., successful payment callbacks).

---

## 7. Non-Functional Requirements (NFRs) & Observability
- **AI Tracing:** Use tools (e.g., LangSmith or Phoenix) to monitor agent steps, token usage, and hallucination rates.
- **Telemetry:** Distributed tracing for API latency and error logging.
- **Scalability:** Containerized microservices (Docker/Kubernetes) to handle morning traffic spikes (attendance logging).
- **Security:** End-to-end encryption for chat, WAF (Web Application Firewall), and strict input sanitization to prevent prompt injection attacks on the AI agents.

Once you update the specifications then remove all prompt histories and works that done by claude just let the .claude foler kept. I want project to be cleaned.
```

## Response snapshot

Updated the ASMS technical specification and performed project cleanup as requested.

1.  **Specification Creation**: Generated a comprehensive ASMS Core System Specification in `specs/002-asms-system-spec/spec.md`, covering multi-agent orchestration, user roles, core modules, and NFRs.
2.  **Validation**: Created a specification quality checklist in `specs/002-asms-system-spec/checklists/requirements.md` and verified all requirements.
3.  **Cleanup**: Removed `CLAUDE.md` and all prompt histories in `history/prompts/`. The `.claude` folder was preserved.

## Outcome

- ✅ Impact: ASMS vision formalised into a testable specification; project cleaned of legacy Claude artifacts.
- 🧪 Tests: None (specification phase).
- 📁 Files: `specs/002-asms-system-spec/spec.md`, `specs/002-asms-system-spec/checklists/requirements.md`.
- 🔁 Next prompts: Ready for `/sp.plan` to design the system architecture.
- 🧠 Reflection: Comprehensive upfront specification ensures all core tenets (offline resilience, HITL, bilingual UI) are tracked from the start.

## Evaluation notes (flywheel)

- Failure modes observed: None.
- Graders run and results (PASS/FAIL): N/A.
- Prompt variant (if applicable): N/A.
- Next experiment (smallest change to try): Move to system architecture planning.
