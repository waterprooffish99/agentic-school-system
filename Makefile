# ==============================================================================
# ASMS — Agentic School Management System
# Ultimate Developer Experience Orchestrator
# ==============================================================================
# Usage:
#   make install   — Setup local environment from .env.example
#   make up        — Start all services (Docker Compose)
#   make down      — Stop all services
#   make clean     — Stop services and wipe databases
#   make seed      — Seed database with test data
#   make test      — Run pytest suite
#   make logs      — Tail backend + frontend logs
# ==============================================================================

.PHONY: install up down clean seed test logs help

# ── Default Target ─────────────────────────────────────────────────────
help: ## Show this help message
	@echo ""
	@echo "🏫  ASMS — Agentic School Management System"
	@echo "============================================"
	@echo ""
	@echo "Available commands:"
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)
	@echo ""

# ── Environment Setup ──────────────────────────────────────────────────
install: ## Setup local .env from .env.example if it doesn't exist
	@if [ ! -f .env ]; then \
		echo "📋 Creating .env from .env.example..."; \
		cp .env.example .env; \
		echo "✅ .env created — please edit it with your API keys"; \
	else \
		echo "ℹ️  .env already exists — skipping"; \
	fi
	@echo ""
	@echo "📦 Next steps:"
	@echo "   1. Edit .env with your GEMINI_API_KEY and secrets"
	@echo "   2. Run: make up"

# ── Docker Compose Orchestration ───────────────────────────────────────
up: ## Start all services (backend, frontend, postgres, qdrant, redis)
	@echo "🚀 Starting ASMS services..."
	docker compose up -d --build
	@echo ""
	@echo "✅ Services started!"
	@echo "   🌐 Frontend:  http://localhost:3000"
	@echo "   🔌 Backend:   http://localhost:8000"
	@echo "   📊 Docs:      http://localhost:8000/docs"
	@echo "   💾 PostgreSQL: localhost:5432"
	@echo "   🔍 Qdrant:    http://localhost:6333"
	@echo "   ⚡ Redis:     localhost:6379"
	@echo ""
	@echo "Run 'make logs' to view service logs"

down: ## Stop all services
	@echo "🛑 Stopping ASMS services..."
	docker compose down
	@echo "✅ Services stopped"

clean: ## Stop services and wipe databases (volumes)
	@echo "⚠️  This will DELETE all data in PostgreSQL and Qdrant!"
	@read -p "   Are you sure? (y/N): " confirm && [ "$$confirm" = "y" ] || { echo "❌ Cancelled"; exit 1; }
	@echo ""
	@echo "🧹 Cleaning up..."
	docker compose down -v
	@echo "✅ All data wiped. Run 'make up' to start fresh"

# ── Database Operations ────────────────────────────────────────────────
seed: ## Seed database with test data (runs inside backend container)
	@echo "🌱 Seeding database with test data..."
	@if [ -f backend/scripts/ingest_knowledge.py ]; then \
		docker compose exec backend /app/.venv/bin/python -m scripts.ingest_knowledge; \
	else \
		echo "⚠️  Seed script not found: backend/scripts/ingest_knowledge.py"; \
		exit 1; \
	fi
	@echo "✅ Database seeded!"

# ── Testing ────────────────────────────────────────────────────────────
test: ## Run pytest suite inside backend container
	@echo "🧪 Running test suite..."
	docker compose exec backend uv run pytest tests/ -v --tb=short
	@echo ""
	@echo "✅ Tests complete!"

test-cov: ## Run tests with coverage report
	@echo "🧪 Running tests with coverage..."
	docker compose exec backend uv run pytest tests/ -v --cov=src --cov-report=term-missing
	@echo ""
	@echo "✅ Coverage report generated"

# ── Logging & Debugging ────────────────────────────────────────────────
logs: ## Tail logs of backend and frontend services
	@echo "📋 Tailing service logs (Ctrl+C to exit)..."
	docker compose logs -f backend frontend

logs-backend: ## Tail backend logs only
	docker compose logs -f backend

logs-frontend: ## Tail frontend logs only
	docker compose logs -f frontend

ps: ## Show running services status
	@echo "📊 Service Status:"
	docker compose ps

# ── Development Helpers ────────────────────────────────────────────────
shell: ## Open a Python shell inside backend container
	@echo "🐍 Opening Python shell in backend container..."
	docker compose exec backend uv run python

shell-db: ## Open psql shell inside PostgreSQL container
	@echo "💾 Opening psql shell..."
	docker compose exec postgres psql -U postgres -d asms_db

migrate: ## Run database migrations
	@echo "🔄 Running database migrations..."
	docker compose exec backend uv run alembic upgrade head
	@echo "✅ Migrations complete"

# ── Quick Commands for Common Workflows ────────────────────────────────
restart: down up ## Restart all services (down + up)

fresh: clean up seed ## Complete fresh start with seeded data

dev: ## Start only backend in dev mode (for local development)
	@echo "🔧 Starting backend in dev mode..."
	cd backend && uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
