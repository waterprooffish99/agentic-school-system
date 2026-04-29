# Quickstart: ASMS Development Environment

**Date**: 2026-04-10
**Feature**: 003-asms-core-spec

---

## Prerequisites

- **Docker** + **Docker Compose** (v2+)
- **Python 3.12** (managed via `pyenv` + `uv`)
- **Node.js 20+** (managed via `nvm` or system)
- **Make** (for orchestration commands)

---

## Initial Setup

### 1. Environment Configuration

```bash
cp .env.example .env
# Edit .env with your API keys:
# - GEMINI_API_KEY (required for AI chat)
# - SECRET_KEY, JWT_SECRET (auto-generated in example)
```

### 2. Start Infrastructure

```bash
make up
# Starts: PostgreSQL, Redis, Qdrant, Backend (FastAPI), Frontend (Next.js)
# Wait ~30s for health checks to pass
```

### 3. Seed Test Data

```bash
# Run the seeder to create tenant, users, students, attendance records
cd backend
uv run scripts/seed_db.py
```

This creates:
- **Tenant**: `school-alpha-test` (Alpha Test Academy)
- **Users**: Principal (`principal@alphatest.edu`), Teacher, Parent, Accountant
- **Students**: 5 students in Class 10A
- **Attendance**: 7 days of records
- **Transaction**: 1 pending fee waiver (PKR 5,000)
- **Password** for all users: `Test1234!`

### 4. Access Points

| Service | URL | Purpose |
|---------|-----|---------|
| Frontend | http://localhost:3000 | Next.js PWA |
| Backend API | http://localhost:8000 | FastAPI REST |
| API Docs | http://localhost:8000/docs | Swagger UI |
| Qdrant | http://localhost:6333 | Vector DB dashboard |
| PostgreSQL | localhost:5432 | Direct DB access |
| Redis | localhost:6379 | Cache/session |

---

## Development Workflow

### Backend (FastAPI)

```bash
# Backend auto-reloads on file changes (--reload in docker-compose)
make logs-backend     # Tail backend logs
make shell            # Python shell in backend container
make shell-db         # psql shell in PostgreSQL container
make migrate          # Run Alembic migrations
```

### Frontend (Next.js)

```bash
cd frontend
npm run dev           # Development server with HMR
npm run build         # Production build
npm start             # Production server
```

**Note**: Frontend runs locally (not in Docker) for rapid iteration. The hybrid deployment uses Docker for heavy infrastructure (Postgres, Redis, Qdrant, Backend) and local Next.js for UI development.

### Database

```bash
# Seed test data
cd backend && uv run scripts/seed_db.py

# Run migrations
make migrate

# Direct SQL access
docker compose exec postgres psql -U asms_user -d asms_db
```

---

## Testing the MVP

### 1. Login

Navigate to http://localhost:3000/en/login

- **Email**: `principal@alphatest.edu`
- **Password**: `Test1234!`
- **Tenant Domain**: `school-alpha-test`

### 2. Principal Dashboard

After login, you'll see:
- **KPI Cards**: Student count, attendance %, pending revenue, approval queue
- **Pending Approvals**: Widget showing fee transactions awaiting approval
- **Attendance Trends**: Interactive stacked bar chart (Recharts)
- **Recent Activity**: Mock timeline feed
- **Quick Actions**: Shortcut buttons
- **AI Chat Widget**: Floating button (bottom-right) → opens chat with Supervisor Agent

### 3. Sidebar Navigation

All 5 sidebar links are functional:
- **Dashboard** → Principal overview (KPIs + widgets)
- **Attendance** → Date-filtered attendance table
- **Finance** → Transaction ledger with approval status
- **Students** → Searchable student directory (mock data)
- **Academics** → Classes, sections, upcoming events
- **Settings** → Profile, preferences, notifications, security

### 4. AI Chat

Click the floating Sparkles icon (bottom-right) → type a question → get AI response.

**Note**: Requires `GEMINI_API_KEY` in `.env`. Without it, returns 503 "AI service not configured".

---

## Common Commands

```bash
make help             # Show all available commands
make up               # Start all services
make down             # Stop all services
make logs             # Tail backend + frontend logs
make test             # Run pytest suite
make seed             # Seed database
make restart          # Down + up
make fresh            # Wipe data + up + seed
```

---

## Troubleshooting

### Backend won't start

```bash
make logs-backend
# Check for: "DATABASE_URL not set", "Connection refused"
# Verify PostgreSQL is healthy: docker compose ps postgres
```

### Frontend 404 on dashboard routes

```bash
cd frontend && npm run build
# Check for TypeScript/lint errors
# Verify page.tsx exists in src/app/[locale]/dashboard/<route>/
```

### AI Chat returns 503

```bash
# Check .env for GEMINI_API_KEY
grep GEMINI_API_KEY .env
# If missing, add your key and restart backend
```

### Database seeding fails

```bash
# Wipe and recreate
make fresh
# Or manually:
docker compose down -v
make up
cd backend && uv run scripts/seed_db.py
```

---

## Production Deployment (Phase 5)

```bash
# Build frontend Docker image (TBD — needs frontend/Dockerfile)
cd frontend && docker build -t asms-frontend .

# Production compose
docker compose -f docker-compose.prod.yml up -d
```
