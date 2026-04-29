# Feature Specification: ASMS Core System Specification

**Feature Branch**: `002-asms-system-spec`  
**Created**: 2026-04-04  
**Status**: Draft  
**Input**: User description: "Update ASMS Technical Specification"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Principal/Admin Orchestration (Priority: P1)

As a Principal or School Administrator, I want to use an AI Supervisor agent to oversee school metrics, detect operational anomalies, and query financial data in natural language so I can manage the school effectively with minimal manual reporting.

**Why this priority**: Core value proposition for the "Smart School" vision, providing high-level oversight and automation.

**Independent Test**: Can be tested by asking the Supervisor agent natural language questions (e.g., "Show me fee defaulters for Class 10") and verifying the accuracy of the extracted data and suggested actions.

**Acceptance Scenarios**:

1. **Given** a Principal is logged in, **When** they ask for a summary of today's attendance, **Then** the Supervisor agent queries the database and presents a natural language summary.
2. **Given** a financial anomaly (e.g., unexpected drop in fee collection), **When** the Anomaly sub-agent runs its scheduled check, **Then** it flags the discrepancy to the Principal for review.

---

### User Story 2 - Teacher Administrative Assistant (Priority: P1)

As a Teacher, I want an AI Co-Pilot to assist with generating lesson plans, creating rubrics, and grading subjective answers so I can reduce my administrative workload and focus on student engagement.

**Why this priority**: Directly addresses teacher burnout and improves academic quality through standardized, AI-assisted tools.

**Independent Test**: Can be tested by providing a curriculum guideline and asking for a lesson plan, then verifying the output against the rubric.

**Acceptance Scenarios**:

1. **Given** a curriculum topic, **When** a teacher requests a lesson plan, **Then** the Content Generator sub-agent produces a draft including MCQs and a grading rubric.
2. **Given** a student's text response, **When** the Grading sub-agent evaluates it against a rubric, **Then** it provides a suggested score and feedback for the teacher to approve.

---

### User Story 3 - Parent/Student Support (Priority: P1)

As a Parent or Student, I want 24/7 bilingual (English/Urdu) support via a mobile app or WhatsApp to check fee status, attendance, and academic progress without needing to contact the school office.

**Why this priority**: Enhances transparency and reduces the support burden on school staff.

**Independent Test**: Can be tested by interacting with the support agent in both English and Urdu to retrieve specific student records.

**Acceptance Scenarios**:

1. **Given** a parent asking in Urdu about their child's attendance, **When** the Support agent processes the query, **Then** it provides the correct attendance percentage in Urdu.
2. **Given** a query about fee challans, **When** the agent identifies it as informational, **Then** it generates or provides a link to the PDF challan.

---

### User Story 4 - Offline Resilience & Mobile Accessibility (Priority: P1)

As a User in an area with unstable internet, I want to record attendance and grades offline and have them sync automatically when I am back online so my work is never interrupted.

**Why this priority**: Critical for usability in various regions with inconsistent infrastructure.

**Independent Test**: Can be tested by taking attendance while in airplane mode and verifying it syncs to the server once connectivity is restored.

**Acceptance Scenarios**:

1. **Given** a teacher is offline, **When** they record class attendance, **Then** the data is saved locally to IndexedDB/SQLite.
2. **Given** a pending offline queue, **When** internet connectivity is restored, **Then** the system synchronizes records in the background without conflicts.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: **Multi-Tenancy**: System MUST enforce strict isolation of data and permissions per school (tenant).
- **FR-002**: **RBAC**: System MUST enforce Role-Based Access Control (Super Admin, Principal, Teacher, Accountant, Parent/Student).
- **FR-003**: **Authentication**: System MUST use JWT-based auth with refresh token rotation.
- **FR-004**: **Offline Strategy**: System MUST use local-first architecture (IndexedDB/SQLite) for core operational workflows.
- **FR-005**: **Bilingual Support**: System MUST support English and Urdu with Right-to-Left (RTL) UI compatibility.
- **FR-006**: **Grading Engine**: System MUST support a dynamic grading schema for different curriculum standards.
- **FR-007**: **Document Generation**: System MUST generate digitally signed PDF report cards and fee challans.
- **FR-008**: **Notifications**: System MUST support omnichannel notifications (WhatsApp API, SMS, In-app Push).
- **FR-009**: **Skill Execution**: Agents MUST execute system tasks via a predefined registry of deterministic Skills.
- **FR-010**: **HITL**: All write operations initiated by AI agents MUST require Human-in-the-Loop verification before execution.

### Non-Functional Requirements (ASMS Principles)

- **NFR-001**: **Simplicity**: UI MUST require zero formal training for teachers, parents, or administrators.
- **NFR-002**: **HITL**: All critical decisions (grading, disciplinary, financial) MUST have a human-in-the-loop verification step.
- **NFR-003**: **Mobile-First**: Features MUST be optimized for low-resource mobile devices as a PWA.
- **NFR-004**: **Bilingual**: System MUST support English and Urdu with full RTL UI and localized formatting.
- **NFR-005**: **Offline**: Core workflows MUST function offline and sync conflict-free using CRDTs or background workers.
- **NFR-006**: **Observability**: All system and AI agent actions MUST be traceable (steps, token usage, hallucination rates).
- **NFR-007**: **Cost**: Agentic workflows MUST be optimized to minimize LLM token costs and prevent infinite loops.

### Key Entities *(include if feature involves data)*

- **Tenant**: Represents a school with its own configurations and data isolation.
- **User/Profile**: Contains demographics and credentials with specific roles.
- **Student**: Core entity tracking Academic, Medical, and Disciplinary records.
- **Agent**: Represents Supervisor, Co-Pilot, or Support AI entities.
- **Skill**: A deterministic API function available to agents (e.g., `query_database`, `generate_document`).
- **Attendance**: Records student/staff daily presence.
- **Transaction**: Records fees, payments, and payroll ledgers.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 90% of administrative data queries can be successfully fulfilled via natural language input.
- **SC-002**: Teachers report at least 40% reduction in time spent on lesson planning and grading.
- **SC-003**: Offline synchronization completes within 30 seconds of restoring a 3G-level connection.
- **SC-004**: Zero data leakage between school tenants as verified by security penetration tests.
- **SC-005**: Agentic hallucinations in academic reports are reduced to <1% via HITL and deterministic skills.
