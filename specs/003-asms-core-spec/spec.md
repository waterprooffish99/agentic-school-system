# Feature Specification: ASMS Core Multi-Agent Orchestration Architecture

**Feature Branch**: `003-asms-core-spec`  
**Created**: 2026-04-04  
**Status**: Draft  
**Input**: User description: "Agentic School Management System (ASMS) - Core Multi-Agent Orchestration Architecture"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Principal Dashboard & Analytics (Priority: P1)

As a School Principal, I want to use a natural language interface to query school metrics (like attendance drops or fee defaults) so that I can make data-driven decisions without navigating complex menus.

**Why this priority**: Core value proposition of the "Agentic" system—reducing administrative friction for high-level decision-makers.

**Independent Test**: Can be fully tested by providing a natural language prompt ("Show me attendance trends for Class 10") and verifying that the Data Analyst Subagent retrieves correct data from PostgreSQL and presents it clearly.

**Acceptance Scenarios**:

1. **Given** a Principal is authenticated, **When** they ask for "fee defaulters in Class 10", **Then** the Supervisor agent routes to the Data Analyst Subagent, which generates a safe SQL query and returns the list of students.
2. **Given** an automatic cron-job trigger, **When** the Anomaly Subagent detects a 20% drop in attendance, **Then** it automatically queues an alert in the Principal's dashboard for HITL review.

---

### User Story 2 - Teacher Content Generation & Grading (Priority: P1)

As a Teacher, I want an AI Co-Pilot to generate lesson plans and rubrics based on curriculum guidelines, and to assist in grading subjective assignments, so that I can focus more on student interaction.

**Why this priority**: Directly addresses teacher workload, a primary pain point in traditional SMS.

**Independent Test**: Can be fully tested by uploading a curriculum document to the Vector DB and requesting a lesson plan for a specific topic, then verifying the generated content.

**Acceptance Scenarios**:

1. **Given** a curriculum document in the Vector DB, **When** a teacher requests a lesson plan for "Introduction to Algebra", **Then** the Content Generator Subagent retrieves context via `search_vector_context` and produces a draft lesson plan and rubric.
2. **Given** a student's text submission, **When** the Grading Subagent evaluates it against a defined rubric, **Then** it extracts a score and provides feedback, which is then queued for Teacher (HITL) approval.

---

### User Story 3 - Parent/Student Support & Bilingual Access (Priority: P2)

As a Parent, I want to check my child's attendance and fee status via WhatsApp or a mobile app in Urdu so that I can stay informed regardless of my technical proficiency or language preference.

**Why this priority**: Essential for inclusivity and stakeholder engagement in diverse environments.

**Independent Test**: Can be fully tested by sending a WhatsApp message in Urdu asking for "attendance status" and receiving a correct, localized response.

**Acceptance Scenarios**:

1. **Given** a parent sends a query in Urdu, **When** the Triage Subagent identifies it as informational, **Then** the Translation Subagent ensures the response remains culturally appropriate and technically accurate in Urdu.
2. **Given** a parent asks about fee status, **When** the agent identifies the need for a document, **Then** it triggers `generate_document` and dispatches the fee challan PDF via `trigger_notification`.

---

### User Story 4 - Offline Attendance Recording (Priority: P1)

As a Teacher in a classroom with unstable internet, I want to take student attendance on my mobile device while offline so that my workflow isn't interrupted by connectivity issues.

**Why this priority**: Foundational NFR for resilience in real-world educational environments.

**Independent Test**: Can be tested by taking attendance in the web application while offline, then reconnecting and verifying that the records sync correctly to the central relational database.

**Acceptance Scenarios**:

1. **Given** a mobile device is offline, **When** a teacher records attendance, **Then** the data is saved to local-first storage.
2. **Given** a restored connection, **When** the background service worker triggers, **Then** the local queue is synchronized with the server using conflict-free data synchronization.

## Edge Cases

- **Hallucination in Grading**: What happens when the Grading Subagent provides an illogical score? (Mitigation: Strict HITL approval required for all `update_record` operations).
- **Prompt Injection**: How does the system handle a user trying to manipulate the SQL generation? (Mitigation: Use of "Skills" as a deterministic boundary and strict input sanitization).
- **Simultaneous Offline Sync**: How are conflicts handled when two teachers update the same record offline? (Mitigation: Use of Conflict-free Replicated Data Types (CRDTs) or Last-Writer-Wins policies defined in the Offline Strategy).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: **Multi-Agent Orchestration**: System MUST utilize a Supervisor-Worker model where agents call deterministic Skills.
- **FR-002**: **Skill Registry**: System MUST provide a registry of APIs (e.g., `query_database`, `generate_document`) built specifically for Agent consumption.
- **FR-003**: **Bilingual RTL Support**: System MUST support English and Urdu with full RTL UI and localized date/time formatting.
- **FR-004**: **Offline Resilience**: Mobile PWA MUST support local-first data entry (IndexedDB/SQLite) and background synchronization.
- **FR-005**: **RBAC & Multi-tenancy**: System MUST isolate data per tenant (school) and enforce role-based access for Super Admin, Principal, Teacher, Accountant, and Parent/Student.
- **FR-006**: **HITL for Write Operations**: Any AI-initiated record update MUST be queued for human approval before persisting.
- **FR-007**: **Automated Document Generation**: System MUST support generating digitally signed PDFs for report cards and fee challans.

### Non-Functional Requirements (ASMS Principles)

- **NFR-001**: **Simplicity**: UI MUST require zero formal training; agents should guide users via natural language.
- **NFR-002**: **Agentic with HITL**: All critical decisions (grading, financial, disciplinary) MUST have a human verification step.
- **NFR-003**: **Mobile & Offline**: Features MUST be mobile-first and offline-resilient using local-first storage and background synchronization.
- **NFR-004**: **Bilingual**: System MUST support English and Urdu with full RTL UI and internationalization routing.
- **NFR-005**: **Fail-Fast Boot**: Server MUST validate all environment variables on startup and refuse to boot if critical configuration is missing.
- **NFR-006**: **Infrastructure Stability**: All dependencies MUST be managed with strictly pinned stable versions to ensure deterministic behavior.
- **NFR-007**: **Observability**: System MUST trace agent steps, resource usage, and performance metrics via specialized monitoring tools.

### Key Entities *(include if feature involves data)*

- **Tenant**: Represents a school unit; provides isolation boundaries.
- **User/Profile**: Stores credentials, roles, and localized preferences.
- **Student**: Central entity for Demographics, Academic, and Medical records.
- **Agent/Subagent**: Logical entities defining orchestration logic and "Skill" access levels.
- **Skill**: Deterministic system functions mapped to specific actions.
- **Ledger/Transaction**: Relational records for financial transparency.
- **Knowledge Context**: Unstructured data for school policies and curricula stored in a searchable format.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: **Orchestration Efficiency**: 95% of subagent requests successfully call the correct Skill on the first attempt.
- **SC-002**: **Offline Consistency**: 100% of offline-recorded attendance records sync correctly without data corruption upon reconnection.
- **SC-003**: **User Training**: A new teacher can record attendance and generate a lesson plan in under 5 minutes without reading a manual.
- **SC-004**: **Bilingual Coverage**: 100% of user-facing strings are localized in both English and Urdu with correct RTL rendering.
- **SC-005**: **Boot Integrity**: 100% of startup failures due to missing config are caught during the boot sequence before the app accepts requests.
