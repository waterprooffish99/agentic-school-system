"""
ASMS Test Configuration — Shared Fixtures.

Provides:
- Test FastAPI app (in-memory, no real DB required)
- JWT tokens for each RBAC role
- Mock database session
- HTTPX async test client
"""

import os
from datetime import UTC, datetime, timedelta
from typing import AsyncGenerator, Generator
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import UUID, uuid4

# ── MUST set env vars BEFORE any config import ───────────────────────

TEST_SECRET = "test-secret-key-for-jwt-signing-must-be-32-chars-min"
TEST_TENANT_ID = uuid4()
TEST_ALGORITHM = "HS256"

os.environ["SECRET_KEY"] = TEST_SECRET
os.environ["JWT_SECRET"] = TEST_SECRET
os.environ["JWT_ALGORITHM"] = TEST_ALGORITHM
os.environ["DATABASE_URL"] = "postgresql+asyncpg://test:test@localhost:5432/test"
os.environ["REDIS_URL"] = "redis://localhost:6379/1"
os.environ["APP_ENV"] = "testing"

import jwt
import pytest
from fastapi.testclient import TestClient

from src.core.config import Settings

# Clear the settings cache so it picks up our test env vars
Settings.model_rebuild()

# ── JWT Token Factory ─────────────────────────────────────────────────


def create_test_token(
    role: str,
    user_id: UUID | None = None,
    tenant_id: UUID | None = None,
    email: str = "test@school.com",
) -> str:
    """Create a valid JWT for testing."""
    uid = user_id or uuid4()
    tid = tenant_id or TEST_TENANT_ID
    payload = {
        "sub": str(uid),
        "tenant_id": str(tid),
        "role": role,
        "email": email,
        "exp": datetime.now(UTC) + timedelta(hours=1),
        "iat": datetime.now(UTC),
        "type": "access",
    }
    return jwt.encode(payload, TEST_SECRET, algorithm=TEST_ALGORITHM)


# Pre-baked tokens for each role
TOKENS = {
    "SuperAdmin": create_test_token("SuperAdmin"),
    "Principal": create_test_token("Principal"),
    "Teacher": create_test_token("Teacher"),
    "Accountant": create_test_token("Accountant"),
    "Parent": create_test_token("Parent"),
    "Student": create_test_token("Student"),
}

# ── Fixtures ──────────────────────────────────────────────────────────


@pytest.fixture
def test_settings() -> Settings:
    """Return test settings with in-memory-compatible config."""
    from src.core.config import get_settings

    get_settings.cache_clear()
    return get_settings()


@pytest.fixture
def mock_db_session() -> AsyncMock:
    """Provide a mocked async database session."""
    session = AsyncMock()
    session.execute = AsyncMock()
    session.flush = AsyncMock()
    session.commit = AsyncMock()
    session.rollback = AsyncMock()
    session.add = MagicMock()
    return session


@pytest.fixture
def auth_headers_principal() -> dict[str, str]:
    """Authorization headers for a Principal user."""
    return {
        "Authorization": f"Bearer {TOKENS['Principal']}",
        "X-Tenant-ID": str(TEST_TENANT_ID),
    }


@pytest.fixture
def auth_headers_parent() -> dict[str, str]:
    """Authorization headers for a Parent user (low privilege)."""
    return {
        "Authorization": f"Bearer {TOKENS['Parent']}",
        "X-Tenant-ID": str(TEST_TENANT_ID),
    }


@pytest.fixture
def auth_headers_teacher() -> dict[str, str]:
    """Authorization headers for a Teacher user."""
    return {
        "Authorization": f"Bearer {TOKENS['Teacher']}",
        "X-Tenant-ID": str(TEST_TENANT_ID),
    }


@pytest.fixture
def auth_headers_accountant() -> dict[str, str]:
    """Authorization headers for an Accountant user."""
    return {
        "Authorization": f"Bearer {TOKENS['Accountant']}",
        "X-Tenant-ID": str(TEST_TENANT_ID),
    }
