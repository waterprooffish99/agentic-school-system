"""
ASMS FastAPI Application Entry Point.

Wires all API routers together and configures:
- Fail-fast startup validation
- Connection pool lifecycle
- OpenAPI metadata for Agent Supervisor discovery
- CORS for PWA frontend
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.core.config import ConfigValidationError, get_settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan: init pools → yield → close pools.

    Called automatically by FastAPI on startup/shutdown.
    """
    from src.core.config import get_settings
    from src.database.session import close_db_pools, init_db_pools

    settings = get_settings()  # Fail-fast if env is invalid

    # Initialize Langfuse tracing (graceful degradation)
    from src.core.tracing import initialize_tracing
    initialize_tracing(
        public_key=settings.langfuse_public_key,
        secret_key=settings.langfuse_secret_key,
        host=settings.langfuse_host,
    )

    # Initialize connection pools
    await init_db_pools(settings)

    yield

    # Cleanup
    await close_db_pools()

    # Flush Langfuse traces
    from src.core.tracing import get_tracer
    get_tracer().shutdown()


def create_app() -> FastAPI:
    """
    Create and configure the ASMS FastAPI application.

    Registers all routers with versioned v1 prefix.
    """
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description=(
            "Agentic School Management System (ASMS) API.\n\n"
            "This API serves two purposes:\n\n"
            "1. **Frontend PWA**: Standard REST endpoints for the Next.js "
            "offline-resilient mobile application.\n\n"
            "2. **Agent Skills**: Endpoints under `/v1/skills/` are deterministic "
            "functions that AI Subagents call to interact with the system. "
            "Each Skill endpoint has comprehensive OpenAPI documentation describing "
            "its purpose, input contract, and when to call it.\n\n"
            "## Authentication\n"
            "All endpoints require JWT Bearer token via `Authorization` header.\n"
            "Multi-tenant isolation is enforced via the JWT `tenant_id` claim.\n\n"
            "## RBAC\n"
            "Each endpoint declares required roles. Inspect the OpenAPI spec "
            "to see which roles can call which endpoints.\n\n"
            "## Agent Skills Registry\n"
            "The following endpoints are callable by AI agents:\n\n"
            "| Skill | Endpoint | Purpose |\n"
            "|-------|----------|---------|\n"
            "| `query_database` | `POST /v1/skills/query_database` | Read-only SQL analytics |\n"
            "| `generate_document` | `POST /v1/skills/generate_document` | PDF generation |\n"
            "| `create_transaction` | `POST /v1/finance/transactions` | Queue financial action |\n"
            "| `approve_transaction` | `PATCH /v1/finance/transactions/{id}/approve` | HITL approval |\n"
            "| `sync_attendance` | `POST /v1/attendance/sync` | Offline batch sync |\n"
            "| `chat` | `POST /v1/chat` | AI Academic Mentor (Supervisor Agent) |\n"
        ),
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # CORS for PWA frontend
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Register Routers ──────────────────────────────────────────

    # Attendance (US4 — MVP)
    from src.api.v1.attendance import router as attendance_router

    app.include_router(attendance_router)

    # Finance & HITL
    from src.api.v1.finance import router as finance_router

    app.include_router(finance_router)

    # Students
    from src.api.v1.students import router as students_router

    app.include_router(students_router)

    # Academics
    from src.api.v1.academics import router as academics_router

    app.include_router(academics_router)

    # Agent Skills
    from src.skills.db_query import router as db_query_router
    from src.skills.doc_gen import router as doc_gen_router

    app.include_router(db_query_router)
    app.include_router(doc_gen_router)

    # AI Chat (Supervisor Agent)
    from src.api.v1.chat import router as chat_router

    app.include_router(chat_router)

    # TODO: Students router
    # TODO: Agent orchestration router (Supervisor endpoint)

    # Auth
    from src.api.v1.auth import router as auth_router

    app.include_router(auth_router)

    return app


app = create_app()
