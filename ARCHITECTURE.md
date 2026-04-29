# 🏗️ Architecture — Agentic School Management System

> **Intelligence Awakening**: How we built a safe, multi-agent AI platform for schools without letting the AI run wild.

---

## 📖 Table of Contents

- [1. Design Philosophy](#1-design-philosophy)
- [2. Multi-Agent Orchestration](#2-multi-agent-orchestration)
- [3. The Skill Layer (Deterministic APIs)](#3-the-skill-layer-deterministic-apis)
- [4. Offline-First Sync Strategy](#4-offline-first-sync-strategy)
- [5. Human-in-the-Loop (HITL) Architecture](#5-human-in-the-loop-hitl-architecture)
- [6. Multi-Tenancy & RBAC](#6-multi-tenancy--rbac)
- [7. Data Architecture](#7-data-architecture)
- [8. Security & Observability](#8-security--observability)
- [9. Deployment Architecture](#9-deployment-architecture)

---

## 1. Design Philosophy

### The Problem with Traditional School Management Systems

Traditional SMS platforms are **form-heavy, navigation-complex, and rigid**. They require training, assume constant connectivity, and offer zero intelligent assistance. Teachers spend more time fighting the UI than teaching students.

### Our Solution: Agentic, But Bounded

ASMS uses a **Supervisor-Worker Agent Model** where AI agents interpret natural language requests and execute validated, deterministic **Skills** (API functions). Agents **do not write code or execute arbitrary logic**. They are restricted to a curated registry of skills with strict input/output contracts, tenant isolation, and mandatory human approval for all write operations.

**Three Pillars**:
1. **Simplicity First**: Zero formal training required. Agents guide users via conversation.
2. **Safety by Design**: Skills are deterministic boundaries. No hallucination, no code injection.
3. **Offline Resilience**: Local-first architecture ensures uninterrupted operation in low-connectivity environments.

---

## 2. Multi-Agent Orchestration

### Supervisor-Worker Model

```
┌─────────────────────────────────────────────────────────────┐
│                     User (PWA / WhatsApp)                    │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                  Supervisor Agent                            │
│  /backend/src/agents/supervisor.py                           │
│  - Parses user intent via LLM classification                 │
│  - Validates RBAC permissions                                │
│  - Routes to appropriate Subagent                            │
│  - Enforces HITL gates on write operations                   │
│  - Formats response in user's preferred language             │
└──────┬──────────┬───────────┬───────────┬────────────────────┘
       │          │           │           │
  ┌────▼────┐ ┌───▼─────┐ ┌──▼──────┐ ┌──▼──────────┐
  │ Data    │ │ Content │ │ Triage  │ │ Anomaly     │
  │ Analyst │ │Generator│ │ Agent   │ │ Monitor     │
  └────┬────┘ └───┬─────┘ └──┬──────┘ └──┬──────────┘
       │          │           │           │
  ┌────▼────┐ ┌───▼─────┐ ┌──▼──────┐ ┌──▼──────────┐
  │ Grader  │ │Translator│ │         │ │             │
  │ Agent   │ │ Agent    │ │         │ │             │
  └─────────┘ └──────────┘ └─────────┘ └─────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────────┐
│                     Skill Layer (FastAPI)                     │
│  query_database | search_vector_context | generate_document  │
│  trigger_notification | attendance_sync | update_record      │
└─────────────────────────────────────────────────────────────┘
```

### Agent Execution Flows

#### Read Query: *"Show me attendance trends"*
```
User → Supervisor (intent: analytics)
     → Data Analyst Subagent
     → query_database Skill (read-only SQL)
     → Supervisor formats response
     → User
```

#### Content Generation: *"Create a lesson plan for Algebra"*
```
User → Supervisor (intent: content)
     → Content Generator Subagent
     → search_vector_context Skill (retrieves curriculum)
     → Generates draft lesson plan
     → Teacher (HITL) reviews & approves
     → User
```

#### Grading: *"Grade this assignment"*
```
User → Supervisor (intent: grading)
     → Grader Subagent
     → Evaluates against rubric
     → update_record Skill (queued for approval)
     → Teacher (HITL) approves/rejects
     → If approved: persist to DB
     → User
```

#### Parent Query via WhatsApp: *"Fee status in Urdu"*
```
WhatsApp → Triage Subagent (intent: document_request)
         → Translator Subagent (English → Urdu)
         → query_database (fetch fee records)
         → generate_document (PDF challan)
         → trigger_notification (WhatsApp dispatch)
         → Parent
```

---

## 3. The Skill Layer (Deterministic APIs)

**Skills are the ONLY functions agents can invoke.** They are validated, typed, and tenant-isolated API endpoints — not generative code.

### Skill Registry

| Skill | Purpose | Input | Output | HITL Required? |
|-------|---------|-------|--------|:---:|
| **`query_database`** | Execute read-only SQL with tenant isolation | `{ sql, params, timeout_ms }` | `{ rows, count, execution_time_ms }` | ❌ No |
| **`search_vector_context`** | Semantic search in Qdrant for curriculum/policies | `{ query, tenant_id, content_type, top_k }` | `{ results: [{text, score, metadata}] }` | ❌ No |
| **`generate_document`** | Generate digitally signed PDFs (report cards, fee challans) | `{ template_id, data, locale }` | `{ pdf_url, expires_at }` | ❌ No |
| **`trigger_notification`** | Queue notifications via WhatsApp/SMS/In-App | `{ user_id, channel, message, locale }` | `{ queued_id, status }` | ❌ No |
| **`attendance_sync`** | Idempotent sync of offline attendance records | `{ records: [...], tenant_id }` | `{ synced, conflicts }` | ❌ No |
| **`update_record`** | Queue any record update for human approval | `{ table, record_id, changes, approver_role }` | `{ queue_id, status: "PendingApproval" }` | ✅ Yes |

### Skill Security

1. **SQL AST Parsing**: `query_database` parses SQL to an abstract syntax tree. Only `SELECT`, `JOIN`, `WHERE` operations are allowed. No `INSERT`, `UPDATE`, `DELETE`, `DROP`.
2. **Tenant ID Auto-Injection**: Every skill call automatically injects `tenant_id` from the authenticated user's session. Cross-tenant data access is impossible.
3. **Input Sanitization**: All parameters are validated via Pydantic schemas before execution.
4. **Timeout Enforcement**: Skills have hard timeout limits (default: 5s) to prevent runaway queries.

---

## 4. Offline-First Sync Strategy

### The Problem

Teachers in classrooms with unstable internet cannot rely on cloud-only applications. Attendance recording is a **daily, time-critical operation** that cannot fail due to connectivity issues.

### Architecture

```
┌──────────────────────────────────────────────────────┐
│              PWA (Teacher's Mobile Device)            │
│                                                       │
│  ┌─────────────────────────────────────────────────┐ │
│  │  AttendanceMarker.tsx (UI)                       │ │
│  └───────────────────┬─────────────────────────────┘ │
│                      │                                │
│  ┌───────────────────▼─────────────────────────────┐ │
│  │  Sync Service Worker                             │ │
│  │  - Detects online/offline status                 │ │
│  │  - Queues operations in IndexedDB when offline   │ │
│  │  - Triggers sync when connectivity resumes       │ │
│  └───────────────────┬─────────────────────────────┘ │
│                      │                                │
│  ┌───────────────────▼─────────────────────────────┐ │
│  │  IndexedDB (Dexie.js)                            │ │
│  │  - Local-first storage                           │ │
│  │  - Schema: attendance_queue, students_cache      │ │
│  │  - Fields: student_id, date, status,             │ │
│  │            client_timestamp, device_id            │ │
│  └─────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────┘
                      │
                      │ POST /v1/attendance/sync
                      ▼
┌──────────────────────────────────────────────────────────────┐
│                     Backend API                               │
│                                                               │
│  ┌──────────────────────────────────────────────────────────┐│
│  │  attendance_sync Skill                                   ││
│  │  - Validates idempotency key: (student_id, date)         ││
│  │  - Applies Last-Writer-Wins conflict resolution          ││
│  │  - Returns sync confirmation + conflict report           ││
│  └──────────────────────────────────────────────────────────┘│
│                      │                                         │
│  ┌───────────────────▼──────────────────────────────────────┐│
│  │  PostgreSQL (attendance table)                            ││
│  │  - Unique constraint: (student_id, date, tenant_id)      ││
│  │  - is_synced: boolean flag                               ││
│  └──────────────────────────────────────────────────────────┘│
└──────────────────────────────────────────────────────────────┘
```

### Last-Writer-Wins Conflict Resolution

When two offline devices sync conflicting records for the same `(student_id, date)`:

1. **Idempotency Key**: Each record includes `(student_id, date, client_timestamp, device_id)`.
2. **Server Logic**:
   - If server record exists and `client_timestamp > server_timestamp`: **Client wins**, server updates.
   - If `client_timestamp < server_timestamp`: **Server wins**, client receives updated record.
   - If timestamps are equal: **Merge** (prefer `Present` over `Absent` as the more conservative state).
3. **Conflict Report**: Server returns `{ synced: N, conflicts: [{student_id, resolution}] }` for client reconciliation.

### Why Last-Writer-Wins (Not Full CRDTs)?

| Approach | Complexity | Use Case Fit | Decision |
|----------|-----------|--------------|----------|
| **Last-Writer-Wins (LWW)** | Low | Attendance is a simple state (Present/Absent/Late/Leave) with clear timestamps | ✅ **Chosen** |
| **Full CRDTs** | High | Complex merge scenarios (e.g., collaborative document editing) | ❌ Overkill for attendance |
| **Operational Transform** | Very High | Real-time collaborative editors (Google Docs) | ❌ Unnecessary |

**Rationale**: Attendance records are **atomic, timestamped, and non-overlapping** in normal operation. LWW handles the rare edge case of simultaneous edits with minimal complexity.

---

## 5. Human-in-the-Loop (HITL) Architecture

### The HITL Queue

All write operations proposed by agents enter a **pending approval queue** before persistence:

```
Agent proposes update
       │
       ▼
┌──────────────────────────────┐
│  HITL Queue (Redis/Postgres)  │
│  - queue_id: UUID             │
│  - table: "transactions"      │
│  - record_id: UUID            │
│  - changes: {amount: 5000}    │
│  - proposed_by: "Grader"      │
│  - approver_role: "Principal" │
│  - status: "PendingApproval"  │
│  - created_at: ISO8601        │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│  HITL Dashboard (Frontend)    │
│  - Lists pending approvals    │
│  - Shows proposed changes     │
│  - Diff viewer (old vs new)   │
│  - Approve / Reject buttons   │
└──────────────┬───────────────┘
               │
        ┌──────┴──────┐
        ▼             ▼
   Approved       Rejected
        │             │
        ▼             ▼
┌──────────────┐ ┌──────────────┐
│ Persist to   │ │ Discard +    │
│ PostgreSQL   │ │ Notify Agent │
└──────────────┘ └──────────────┘
```

### HITL Approval Matrix

| Action | Proposed By | Approver Role | Gate Type |
|--------|-------------|---------------|-----------|
| Grade update | Grader Subagent | Teacher | **Mandatory** |
| Financial transaction | Data Analyst / Agent | Accountant / Principal | **Mandatory** |
| Disciplinary record | Teacher / Agent | Principal | **Mandatory** |
| Lesson plan publish | Content Generator | Teacher | Optional (auto-publish after 24h) |
| Anomaly alert | Anomaly Monitor | Principal | Informational (no approval needed) |
| Notification dispatch | Triage Subagent | System | Automated (pre-approved templates) |

---

## 6. Multi-Tenancy & RBAC

### Tenant Isolation

Every relational table includes a `tenant_id` UUID column. All Skills automatically inject `tenant_id` from the authenticated user's JWT token:

```python
# Example: query_database Skill
async def query_database(sql: str, params: dict, tenant_id: str):
    # Automatic tenant scoping
    params["tenant_id"] = tenant_id
    sql += " WHERE tenant_id = :tenant_id"
    # Execute with tenant-isolated connection
    return await execute_read_query(sql, params)
```

### RBAC Skill Access Matrix

| Role | query_database | search_vector_context | generate_document | trigger_notification | attendance_sync | update_record |
|------|:---:|:---:|:---:|:---:|:---:|:---:|
| **SuperAdmin** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Principal** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Teacher** | ✅ (own class) | ✅ | ✅ (own content) | ✅ (own class) | ✅ | ✅ (own class, HITL) |
| **Accountant** | ✅ (financial) | ❌ | ✅ (financial docs) | ✅ (financial) | ❌ | ✅ (financial, HITL) |
| **Parent** | ✅ (own child) | ❌ | ✅ (own child docs) | ❌ | ❌ | ❌ |
| **Student** | ✅ (own) | ✅ | ❌ | ❌ | ❌ | ❌ |

---

## 7. Data Architecture

### PostgreSQL Schema (Relational)

```
tenants (id, name, domain, config:JSONB)
  │
  ├── users (id, tenant_id, email, role, preferred_language:en/ur)
  │     │
  │     ├── students (id, tenant_id, user_id, parent_user_id, class_name, section)
  │     │     │
  │     │     └── attendance (id, student_id, date, status, recorded_by, is_synced)
  │     │
  │     └── transactions (id, tenant_id, user_id, amount, type, status, approval_status)
```

### Qdrant Collections (Vector)

**Collection: `knowledge_context`**
- **Vector Dimension**: 768 or 1536 (Gemini/OpenAI embeddings)
- **Payload**: `{ tenant_id, content_type: "Policy|Curriculum|Rule", text, metadata }`
- **Use Case**: Semantic retrieval for Content Generator and Triage subagents

### Redis Usage

| Key Pattern | Purpose | TTL |
|-------------|---------|-----|
| `session:{user_id}` | User session cache | 24h |
| `hitl_queue:{queue_id}` | Pending approval records | 7d |
| `rate_limit:{user_id}:{skill}` | Skill invocation rate limiting | 1m sliding window |
| `cron:anomaly_monitor:{tenant_id}` | Anomaly detection scheduling | Cron-triggered |

---

## 8. Security & Observability

### Security Layers

1. **Non-Root Docker Containers**: All services run as unprivileged users.
2. **Fail-Fast Boot**: Backend validates `DATABASE_URL`, `REDIS_URL`, `QDRANT_URL`, `GEMINI_API_KEY`, `JWT_SECRET` on startup. Refuses to boot if any are missing.
3. **Prompt Injection Sanitization**: Middleware strips adversarial patterns from all LLM inputs.
4. **JWT-Based Auth**: Tokens include `tenant_id`, `role`, `user_id`. Verified on every request.
5. **Secrets Management**: All secrets via `.env` files — never hardcoded, never committed.

### Observability Stack

| Tool | Purpose | Tracked Metrics |
|------|---------|-----------------|
| **Langfuse / Phoenix** | Agent step tracing | Routing accuracy, skill invocation success, LLM latency |
| **Prometheus** | Infrastructure metrics | CPU, memory, request rates, error rates |
| **Grafana** | Dashboarding | p95 latency, offline sync success rate, HITL queue depth |
| **Structured Logging** | Debugging | JSON logs with `tenant_id`, `user_id`, `request_id` correlation |

---

## 9. Deployment Architecture

### Docker Compose Topology

```yaml
services:
  frontend:     # Next.js PWA (Port 3000)
  backend:      # FastAPI API (Port 8000)
  postgres:     # PostgreSQL 16 (Port 5432)
  qdrant:       # Qdrant Vector DB (Port 6333)
  redis:        # Redis 7 (Port 6379)
  pgadmin:      # pgAdmin (Port 5050, dev only)
```

### Security Measures

- **Non-root users** in all Dockerfiles
- **Health checks** with retry logic (backend waits for postgres/redis/qdrant)
- **Volume mounts** for persistent data with restricted permissions
- **Network isolation** via Docker networks (`frontend-net`, `backend-net`)

### Health Check Sequence

```
1. PostgreSQL starts → health check passes
2. Redis starts → health check passes
3. Qdrant starts → health check passes
4. Backend starts → validates env vars → connects to DBs → /health endpoint returns 200
5. Frontend starts → validates BACKEND_URL → serves PWA → / returns 200
```

---

## 📎 References

| Document | Link |
|----------|------|
| [Agent Registry](specs/003-asms-core-spec/Agent_Registry.md) | Complete skill I/O contracts and subagent definitions |
| [Data Model](specs/003-asms-core-spec/data-model.md) | Full PostgreSQL schemas and Qdrant payload schemas |
| [API Contracts](specs/003-asms-core-spec/contracts/) | OpenAPI specifications for all endpoints |
| [Implementation Tasks](specs/003-asms-core-spec/tasks.md) | Phase-by-phase task breakdown |

---

<p align="center">
  <strong>Architecture v1.0 — Intelligence Awakening Phase</strong>
</p>
