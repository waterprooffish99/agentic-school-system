# Agent Registry: ASMS Multi-Agent Orchestration Platform

**Feature**: 003-asms-core-spec | **Date**: 2026-04-04
**Status**: Draft — Awaiting Lead Architect Approval

> **Design Principle**: Agents do NOT write code or execute arbitrary logic. They invoke deterministic **Skills** (validated API functions) with strict input/output contracts. All critical write operations require HITL (Human-in-the-Loop) approval.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     User (PWA / WhatsApp)                    │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                  Supervisor Agent                            │
│  /backend/src/agents/supervisor.py                           │
│  - Routes user intent to correct Subagent                    │
│  - Enforces RBAC + HITL gates                               │
│  - Validates Skill outputs before returning                  │
└────────────┬────────────┬────────────┬───────────────────────┘
             │            │            │
      ┌──────▼──────┐ ┌───▼──────┐ ┌──▼──────────────┐
      │ Data Analyst│ │ Content  │ │   Triage        │
      │ Subagent    │ │ Generator│ │   Subagent      │
      └──────┬──────┘ └───┬──────┘ └──┬──────────────┘
             │            │           │
      ┌──────▼──────┐ ┌───▼──────┐ ┌──▼──────────────┐
      │   Grader    │ │ Anomaly  │ │  Translator     │
      │  Subagent   │ │ Monitor  │ │   Subagent      │
      └─────────────┘ └──────────┘ └─────────────────┘
             │            │            │
             ▼            ▼            ▼
┌─────────────────────────────────────────────────────────────┐
│                     Skill Layer (FastAPI)                     │
│  query_database | search_vector_context | generate_document  │
│  trigger_notification | attendance_sync | ...                │
└─────────────────────────────────────────────────────────────┘
             │            │            │
             ▼            ▼            ▼
┌─────────────────────────────────────────────────────────────┐
│                 Data Layer                                    │
│  PostgreSQL | Qdrant (Vector) | Redis (Cache/Queues)         │
└─────────────────────────────────────────────────────────────┘
```

---

## 1. Skills (Deterministic API Functions)

Skills are the ONLY functions agents can call. They are validated, typed, and tenant-isolated.

### 1.1 `query_database`

| Field | Value |
|-------|-------|
| **Name** | `query_database` |
| **Path** | `/backend/src/skills/db_query.py` |
| **Purpose** | Execute read-only SQL queries against PostgreSQL with tenant isolation |
| **Input** | `{ "sql": "SELECT ...", "params": {"tenant_id": "UUID"}, "timeout_ms": 5000 }` |
| **Output** | `{ "rows": [...], "count": int, "execution_time_ms": int }` |
| **Errors** | `WriteQueryError`, `TenantIsolationViolation`, `QueryTimeout`, `InvalidSQLSyntax` |
| **Validation** | SQL parsed to AST; only SELECT/JOIN/WHERE allowed; automatic tenant_id injection |
| **Used By** | Data Analyst Subagent, Anomaly Monitor |

---

### 1.2 `search_vector_context`

| Field | Value |
|-------|-------|
| **Name** | `search_vector_context` |
| **Path** | `/backend/src/skills/vector_search.py` |
| **Purpose** | Semantic search over curriculum, policies, and school knowledge in Qdrant |
| **Input** | `{ "query": "string", "tenant_id": "UUID", "content_type": "Curriculum\|Policy\|Rule", "top_k": 5 }` |
| **Output** | `{ "results": [{"text": "...", "score": float, "metadata": {...}}] }` |
| **Errors** | `VectorDBUnavailable`, `InvalidQuery`, `TenantDataNotFound` |
| **Validation** | Query embedding generated via pinned model; tenant_id filter applied at Qdrant level |
| **Used By** | Content Generator Subagent, Triage Subagent |

---

### 1.3 `generate_document`

| Field | Value |
|-------|-------|
| **Name** | `generate_document` |
| **Path** | `/backend/src/skills/doc_gen.py` |
| **Purpose** | Generate digitally signed PDFs (report cards, fee challans, certificates) |
| **Input** | `{ "template_id": "report-card\|fee-challan\|certificate", "data": {...}, "locale": "en\|ur" }` |
| **Output** | `{ "pdf_url": "https://storage.asms.com/docs/UUID.pdf", "expires_at": "ISO8601" }` |
| **Errors** | `TemplateNotFound`, `DataValidationError`, `PDFGenerationFailed` |
| **Validation** | Template schema validated via Pydantic; data sanitized; digital signature applied |
| **Used By** | Triage Subagent, Grader Subagent (for feedback reports) |

---

### 1.4 `trigger_notification`

| Field | Value |
|-------|-------|
| **Name** | `trigger_notification` |
| **Path** | `/backend/src/skills/notifier.py` |
| **Purpose** | Queue notifications via WhatsApp/SMS/In-App channels |
| **Input** | `{ "user_id": "UUID", "channel": "whatsapp\|sms\|in_app", "message": "string", "locale": "en\|ur", "attachments": ["url"] }` |
| **Output** | `{ "queued_id": "UUID", "status": "queued", "estimated_delivery": "ISO8601" }` |
| **Errors** | `ChannelUnavailable`, `InvalidPhoneNumber`, `MessageTooLong`, `UserNotFound` |
| **Validation** | Message length checked; locale-appropriate template used; rate-limited via Redis |
| **Used By** | Triage Subagent, Anomaly Monitor, Supervisor (for alerts) |

---

### 1.5 `attendance_sync`

| Field | Value |
|-------|-------|
| **Name** | `attendance_sync` |
| **Path** | `/backend/src/services/attendance_sync.py` |
| **Purpose** | Idempotent sync of offline attendance records with conflict resolution |
| **Input** | `{ "records": [{"student_id": "UUID", "date": "YYYY-MM-DD", "status": "Present\|Absent\|Late\|Leave", "client_timestamp": "ISO8601", "device_id": "string"}], "tenant_id": "UUID" }` |
| **Output** | `{ "synced": int, "conflicts": [{"student_id": "...", "resolution": "client-wins\|server-wins\|merge"}] }` |
| **Errors** | `StudentNotFound`, `InvalidDate`, `DuplicateRecord` |
| **Validation** | Idempotent key: `(student_id, date, client_timestamp)`; Last-Writer-Wins policy; tenant-scoped |
| **Used By** | PWA Sync Service Worker (direct, not via agent) |

---

### 1.6 `update_record` (HITL-Gated)

| Field | Value |
|-------|-------|
| **Name** | `update_record` |
| **Path** | `/backend/src/services/hitl_queue.py` |
| **Purpose** | Queue any record update for human approval before persistence |
| **Input** | `{ "table": "students\|attendance\|transactions", "record_id": "UUID", "changes": {...}, "proposed_by": "agent\|user", "approver_role": "Principal\|Teacher\|Accountant" }` |
| **Output** | `{ "queue_id": "UUID", "status": "PendingApproval" }` |
| **Errors** | `InvalidTable`, `UnauthorizedRole`, `MalformedChanges` |
| **Validation** | Changes validated against table schema; approver role must have RBAC permission; audit log created |
| **Used By** | Grader Subagent, Data Analyst (for writes), Supervisor |

---

## 2. Subagents

### 2.1 Supervisor Agent

| Field | Value |
|-------|-------|
| **Name** | `Supervisor` |
| **Path** | `/backend/src/agents/supervisor.py` |
| **Purpose** | Central orchestrator: routes user intent to correct Subagent, enforces RBAC + HITL |
| **Input** | `{ "user_id": "UUID", "tenant_id": "UUID", "role": "Principal\|Teacher\|...", "query": "string", "locale": "en\|ur" }` |
| **Output** | `{ "response": "string", "locale": "en\|ur", "requires_hitl": bool, "hitl_queue_id": "UUID\|null" }` |
| **Skills Called** | All (indirectly, via routing) |
| **Routing Logic** | Intent classification → Subagent selection → Skill invocation → Response formatting |
| **HITL Gates** | Any `update_record` call; financial queries > threshold; disciplinary actions |

---

### 2.2 Data Analyst Subagent

| Field | Value |
|-------|-------|
| **Name** | `DataAnalyst` |
| **Path** | `/backend/src/agents/data_analyst.py` |
| **Purpose** | Natural language → safe SQL → formatted analytics response |
| **Input** | `{ "query": "Show me attendance trends for Class 10", "tenant_id": "UUID" }` |
| **Output** | `{ "sql": "SELECT ...", "result": {...}, "summary": "string", "chart_data": {...} }` |
| **Skills Called** | `query_database` |
| **Constraints** | Read-only SQL generation; no table modifications; tenant_id auto-injected |

---

### 2.3 Content Generator Subagent

| Field | Value |
|-------|-------|
| **Name** | `ContentGenerator` |
| **Path** | `/backend/src/agents/content_gen.py` |
| **Purpose** | Generate lesson plans, rubrics, and educational content from curriculum context |
| **Input** | `{ "task": "Generate lesson plan for Introduction to Algebra", "class_name": "10", "tenant_id": "UUID" }` |
| **Output** | `{ "content": "Lesson plan text...", "rubric": {...}, "suggested_resources": [...] }` |
| **Skills Called** | `search_vector_context` (for curriculum retrieval) |
| **Constraints** | Content marked as `Draft` until Teacher (HITL) approves |

---

### 2.4 Grader Subagent

| Field | Value |
|-------|-------|
| **Name** | `Grader` |
| **Path** | `/backend/src/agents/grader.py` |
| **Purpose** | Evaluate student submissions against defined rubrics with feedback |
| **Input** | `{ "submission_text": "string", "rubric": {...}, "student_id": "UUID", "assignment_id": "UUID" }` |
| **Output** | `{ "score": float, "max_score": float, "feedback": "string", "strengths": [...], "weaknesses": [...] }` |
| **Skills Called** | `update_record` (HITL-gated), `generate_document` (for feedback PDF) |
| **Constraints** | Score is a `Suggestion` until Teacher (HITL) approves; hallucination guardrails via rubric anchoring |

---

### 2.5 Anomaly Monitor Subagent

| Field | Value |
|-------|-------|
| **Name** | `AnomalyMonitor` |
| **Path** | `/backend/src/agents/anomaly_monitor.py` |
| **Purpose** | Cron-triggered detection of statistical anomalies (attendance drops, fee irregularities) |
| **Input** | `{ "trigger": "cron_daily", "tenant_id": "UUID", "metric": "attendance\|fees\|performance" }` |
| **Output** | `{ "anomalies_detected": bool, "alerts": [{"metric": "...", "threshold": "...", "actual": "...", "severity": "low\|medium\|high"}] }` |
| **Skills Called** | `query_database`, `trigger_notification` |
| **Constraints** | Read-only analysis; alerts queued for Principal review (HITL); Redis-backed cron |

---

### 2.6 Triage Subagent

| Field | Value |
|-------|-------|
| **Name** | `Triage` |
| **Path** | `/backend/src/agents/triage.py` |
| **Purpose** | Classify parent/student queries as informational, document request, or escalation |
| **Input** | `{ "query": "string", "locale": "ur\|en", "user_id": "UUID", "channel": "whatsapp\|app" }` |
| **Output** | `{ "intent": "informational\|document_request\|escalation", "response": "string", "requires_action": bool, "action": {"skill": "...", "params": {...}} }` |
| **Skills Called** | `query_database` (for student info), `generate_document` (for fee challans), `trigger_notification` |
| **Constraints** | Bilingual input/output; culturally appropriate Urdu responses; escalation to human for complex cases |

---

### 2.7 Translator Subagent

| Field | Value |
|-------|-------|
| **Name** | `Translator` |
| **Path** | `/backend/src/agents/translator.py` |
| **Purpose** | Bidirectional English ↔ Urdu translation with cultural appropriateness |
| **Input** | `{ "text": "string", "source_lang": "en\|ur", "target_lang": "en\|ur", "context": "formal\|casual\|academic" }` |
| **Output** | `{ "translated_text": "string", "confidence": float, "is_rtl": bool }` |
| **Skills Called** | None (pure LLM call with prompt constraints) |
| **Constraints** | Preserves names, dates, and numbers; cultural sensitivity filter; used as middleware by other subagents |

---

## 3. Execution Flow

### 3.1 Read Query (e.g., "Show attendance trends")
```
User → Supervisor (intent: analytics) → DataAnalyst → query_database → Supervisor → User
```

### 3.2 Content Generation (e.g., "Create lesson plan")
```
User → Supervisor (intent: content) → ContentGenerator → search_vector_context → Draft → Teacher (HITL) → Approved → User
```

### 3.3 Grading (e.g., "Grade this assignment")
```
User → Supervisor (intent: grading) → Grader → update_record (queued) → Teacher (HITL approve/reject) → If approved: persist → User
```

### 3.4 Parent Query via WhatsApp (e.g., "Fee status in Urdu")
```
WhatsApp → Triage (intent: document_request) → Translator (to Urdu) → generate_document (fee challan) → trigger_notification → Parent
```

### 3.5 Anomaly Detection (Cron)
```
Cron → AnomalyMonitor → query_database → If anomaly: trigger_notification (alert to Principal) → Principal Dashboard
```

### 3.6 Offline Attendance Sync
```
PWA (offline) → IndexedDB store → Reconnect → POST /v1/attendance/sync → attendance_sync (idempotent) → PostgreSQL → Sync confirmation
```

---

## 4. HITL Approval Matrix

| Action | Proposed By | Approver Role | Gate Type |
|--------|-------------|---------------|-----------|
| Grade update | Grader Subagent | Teacher | Mandatory |
| Financial transaction | Data Analyst / Agent | Accountant / Principal | Mandatory |
| Disciplinary record | Teacher / Agent | Principal | Mandatory |
| Lesson plan publish | Content Generator | Teacher | Optional (auto-publish after 24h) |
| Anomaly alert | Anomaly Monitor | Principal | Informational (no approval needed) |
| Notification dispatch | Triage Subagent | System | Automated (pre-approved templates) |

---

## 5. RBAC Skill Access Matrix

| Role | query_database | search_vector_context | generate_document | trigger_notification | attendance_sync | update_record |
|------|:---:|:---:|:---:|:---:|:---:|:---:|
| SuperAdmin | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Principal | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Teacher | ✅ (own class) | ✅ | ✅ (own content) | ✅ (own class) | ✅ | ✅ (own class, HITL) |
| Accountant | ✅ (financial) | ❌ | ✅ (financial docs) | ✅ (financial) | ❌ | ✅ (financial, HITL) |
| Parent | ✅ (own child) | ❌ | ✅ (own child docs) | ❌ | ❌ | ❌ |
| Student | ✅ (own) | ✅ | ❌ | ❌ | ❌ | ❌ |

---

## 6. Open Questions for Lead Architect

1. **LLM Provider**: Should we support both Gemini 2.0 Pro and OpenAI as fallback, or commit to a single provider initially?
2. **CRDT vs Last-Writer-Wins**: For offline attendance sync, is Last-Writer-Wins sufficient, or do we need full CRDTs for complex merge scenarios?
3. **WhatsApp Gateway**: Should we use Twilio WhatsApp API, Meta's Cloud API, or a self-hosted solution (e.g., whatsapp-web.js)?
4. **Vector Embedding Model**: Pin to a specific model (e.g., `text-embedding-3-small` at 1536d, or open-source `all-MiniLM-L6-v2` at 384d)?
5. **Tracing**: Langfuse vs Phoenix for agent step tracing — any preference on observability stack?

---

**⚠️ HALT POINT**: Core development (Phase 2+) must NOT begin until this registry is reviewed and approved by the Lead Architect.
