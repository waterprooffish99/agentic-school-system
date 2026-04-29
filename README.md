# 🏫 ASMS — Agentic School Management System

> **Smart School in Your Pocket** — A next-generation, AI-powered school management platform built with multi-agent orchestration, offline-first resilience, and bilingual accessibility.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-005571.svg)](https://fastapi.tiangolo.com/)
[![Next.js 14](https://img.shields.io/badge/Next.js-14-000000.svg)](https://nextjs.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-336791.svg)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-2496ED.svg)](https://www.docker.com/)

---

## ✨ Core Differentiators

### 🤖 Multi-Agent Orchestration
Unlike traditional CRUD apps, ASMS uses a **Supervisor-Worker Agent Model** powered by Gemini AI. Users interact via natural language, and intelligent agents route requests to specialized subagents (Data Analyst, Content Generator, Grader, Triage) that execute deterministic **Skills** (validated API functions). No hallucination, no arbitrary code execution — just safe, bounded AI assistance.

### 🛡️ Human-in-the-Loop (HITL) RBAC Guardrails
Every critical write operation — grading, financial transactions, disciplinary updates — **must be approved by a human** before persistence. Agents can *propose*, but humans *decide*. Built-in Role-Based Access Control (6 roles: SuperAdmin, Principal, Teacher, Accountant, Parent, Student) ensures strict tenant isolation and permission scoping.

### 📡 Offline-First CRDT Sync
Teachers can record attendance in classrooms with **zero internet connectivity**. Data is stored locally in IndexedDB via a service worker queue, then automatically synchronized to PostgreSQL when connectivity resumes. Uses **Last-Writer-Wins** conflict resolution with idempotent sync keys to guarantee 100% data integrity.

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | [Next.js 14](https://nextjs.org/) + TypeScript | PWA with SSR, i18n routing, RTL support |
| **State Management** | IndexedDB (Dexie) + React Context | Offline-first local storage |
| **Styling** | Tailwind CSS + RTL Plugin | Mobile-first, bilingual UI (English/Urdu) |
| **Backend API** | [FastAPI](https://fastapi.tiangolo.com/) (Python 3.12) | Async REST API with Pydantic validation |
| **Package Manager** | [uv](https://github.com/astral-sh/uv) | Ultra-fast Python dependency management |
| **Relational DB** | [PostgreSQL](https://www.postgresql.org/) | Multi-tenant structured data |
| **Vector DB** | [Qdrant](https://qdrant.tech/) | Semantic search for curriculum/policies |
| **Cache/Queue** | [Redis](https://redis.io/) | Session cache, cron queues, rate limiting |
| **AI/LLM** | [Gemini 2.0](https://deepmind.google/technologies/gemini/) | Agent reasoning, natural language processing |
| **Orchestration** | Supervisor-Worker Pattern | Deterministic skill invocation, no code generation |
| **Containerization** | Docker + Docker Compose | Unified deployment, non-root security |

---

## 🚀 Quick Start

### Prerequisites

- **Docker** & **Docker Compose** v2+
- **Make** (pre-installed on macOS/Linux, [install on Windows](https://gnuwin32.sourceforge.net/packages/make.htm))
- **Node.js** 18+ (optional — for local frontend dev)
- **Python** 3.12+ (optional — for local backend dev)

### The Easy Way (Recommended)

```bash
# Clone the repository
git clone https://github.com/your-org/agentic-school-management-system.git
cd agentic-school-management-system

# Setup environment (creates .env from example)
make install

# Edit .env with your GEMINI_API_KEY and secrets
# nano .env  (or your preferred editor)

# Start all services
make up

# Seed database with test data
make seed

# View service logs
make logs
```

### Common Commands

```bash
make install      # Setup .env from .env.example
make up           # Start all services (Docker Compose)
make down         # Stop all services
make clean        # Stop services + wipe databases (fresh start)
make seed         # Seed database with test curriculum data
make test         # Run pytest suite
make logs         # Tail backend + frontend logs
make ps           # Show running services status
make fresh        # Complete fresh start with seeded data
```

### One-Command Deployment (Manual)

If you prefer not to use `make`:

```bash
# Clone the repository
git clone https://github.com/your-org/agentic-school-management-system.git
cd agentic-school-management-system

# Configure environment variables
cp .env.example .env
# Edit .env with your GEMINI_API_KEY and other secrets

# Start all services
docker compose up --build -d

# Check service health
docker compose ps
curl http://localhost:8000/health  # Backend API
curl http://localhost:3000         # Frontend PWA
```

### Services

| Service | Port | Description |
|---------|------|-------------|
| **Frontend (Next.js PWA)** | `3000` | Main user interface, installable PWA |
| **Backend API (FastAPI)** | `8000` | REST API + Agent orchestration |
| **PostgreSQL** | `5432` | Relational database |
| **Qdrant** | `6333` | Vector database for semantic search |
| **Redis** | `6379` | Cache, queues, session storage |
| **pgAdmin** | `5050` | Database administration UI (dev only) |

### Local Development

```bash
# Backend
cd backend
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Frontend
cd frontend
npm install
npm run dev
```

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [🏗️ Architecture](ARCHITECTURE.md) | Multi-agent orchestration, skills, sync strategy |
| [📋 Spec](specs/003-asms-core-spec/spec.md) | User stories, requirements, acceptance criteria |
| [🗺️ Implementation Plan](specs/003-asms-core-spec/plan.md) | Technical decisions, project structure |
| [📊 Data Model](specs/003-asms-core-spec/data-model.md) | PostgreSQL schemas, Qdrant collections |
| [🤖 Agent Registry](specs/003-asms-core-spec/Agent_Registry.md) | Skills, subagents, HITL matrix |
| [🚦 Quickstart Guide](specs/003-asms-core-spec/quickstart.md) | Setup, testing, deployment |

---

## 🎯 User Stories

### 👩‍💼 Principal Dashboard & Analytics (P1)
Natural language queries for school metrics: *"Show me attendance trends for Class 10"* → Agent generates safe SQL → Returns formatted analytics.

### 👩‍🏫 Teacher Content Generation & Grading (P1)
AI co-pilot generates lesson plans from curriculum documents, assists in rubric-based grading with mandatory human approval.

### 👨‍👩‍👧 Parent/Student Support & Bilingual Access (P2)
24/7 WhatsApp/App support in **Urdu and English**. Ask about attendance or fees, receive PDF challans automatically.

### 📴 Offline Attendance Recording (P1) 🎯 MVP
Record attendance **while offline** on mobile. Data syncs automatically when connectivity resumes — zero data loss, zero corruption.

---

## 🏗️ Project Structure

```
agentic-school-management-system/
├── backend/                 # FastAPI backend (Python 3.12)
│   ├── src/
│   │   ├── api/             # FastAPI routes
│   │   ├── models/          # SQLAlchemy models
│   │   ├── services/        # Business logic, sync engines
│   │   ├── agents/          # Supervisor & subagent logic
│   │   ├── skills/          # Deterministic API functions
│   │   └── core/            # Config, auth, middleware
│   └── tests/
├── frontend/                # Next.js PWA (TypeScript)
│   ├── src/
│   │   ├── components/      # RTL-native UI
│   │   ├── pages/           # Route handlers
│   │   ├── lib/             # Offline DB, sync service
│   │   └── app/[locale]/    # i18n routing (en/ur)
│   └── public/              # PWA assets
├── database/                # Migrations, seeds
├── core/                    # Shared utilities
├── specs/                   # Feature specifications
└── docker-compose.yml       # Unified deployment
```

---

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest tests/ -v --cov=src

# Frontend tests
cd frontend
npm run test

# E2E tests (PWA offline simulation)
npm run test:e2e
```

### Offline Testing Checklist
- [ ] Toggle offline mode in Chrome DevTools → Network tab
- [ ] Record attendance for 5 students
- [ ] Verify records stored in IndexedDB (Application tab)
- [ ] Restore connectivity
- [ ] Confirm automatic sync to PostgreSQL
- [ ] Validate zero data loss, zero duplicates

---

## 🔐 Security

- **Non-root Docker containers** for minimized attack surface
- **Fail-fast boot sequence** validates all environment variables before accepting requests
- **Tenant-isolated queries** via automatic `tenant_id` injection in all Skills
- **Prompt injection sanitization** middleware on all LLM inputs
- **HITL gates** prevent unauthorized financial/disciplinary writes
- **JWT-based authentication** with role-scoped claims
- **Secrets management** via `.env` files — never hardcoded

---

## 📈 Performance Goals

| Metric | Target |
|--------|--------|
| PWA response on 3G | < 2 seconds |
| Offline sync time | < 5 seconds |
| API response (p95) | < 500ms |
| Agent routing accuracy | 95% first-attempt success |
| Offline data integrity | 100% sync success |

---

## 🗺️ Roadmap

- [x] **Phase 1**: Project setup, Agent Registry design
- [x] **Phase 2**: Infrastructure, multi-tenancy, RBAC, bilingual login
- [x] **Phase 3**: Offline attendance recording (MVP) ✅
- [ ] **Phase 4**: Principal dashboard & analytics
- [ ] **Phase 5**: Teacher content generation & grading
- [ ] **Phase 6**: Parent/Student bilingual support
- [ ] **Phase 7**: Polish, observability, production hardening

---

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

Built with the vision of transforming school management through **responsible AI** — empowering educators, engaging parents, and enriching student experiences while maintaining absolute human oversight.

---

<p align="center">
  <strong>Made with ❤️ for educators worldwide</strong>
</p>
