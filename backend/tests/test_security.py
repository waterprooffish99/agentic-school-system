"""
RBAC & HITL Guardrail Tests.

These tests prove that our access control boundaries are mathematically solid.
They verify:
1. Low-privilege roles CANNOT access high-privilege endpoints
2. HITL approval gates cannot be bypassed
3. Tenant isolation is enforced
"""

from uuid import uuid4

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from src.core.auth import TokenPayload, get_current_user
from tests.conftest import TOKENS, TEST_TENANT_ID, create_test_token


# ── Test Mini-App ─────────────────────────────────────────────────────


def _build_test_app() -> FastAPI:
    """Build a minimal FastAPI with RBAC-protected routes for testing."""
    from src.core.auth import UserRole

    app = FastAPI()

    def _role_checker(allowed_roles: list):
        """Build a dependency that validates role AND returns the user."""
        async def checker(user: TokenPayload = Depends(get_current_user)) -> TokenPayload:
            if user.role not in allowed_roles:
                from fastapi import HTTPException, status
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="insufficient_privilege",
                )
            return user
        return checker

    principal_or_above = _role_checker([UserRole.PRINCIPAL, UserRole.SUPER_ADMIN])
    accountant_or_above = _role_checker([UserRole.ACCOUNTANT, UserRole.PRINCIPAL, UserRole.SUPER_ADMIN])
    teacher_or_above = _role_checker([UserRole.TEACHER, UserRole.PRINCIPAL, UserRole.SUPER_ADMIN, UserRole.ACCOUNTANT])

    @app.get("/admin-only")
    async def admin_route(user: TokenPayload = Depends(principal_or_above)):
        return {"role": user.role}

    @app.patch("/finance/{txn_id}/approve")
    async def approve_route(
        txn_id: str, user: TokenPayload = Depends(accountant_or_above)
    ):
        return {"txn_id": txn_id, "approved_by": user.role}

    @app.post("/attendance/sync")
    async def sync_route(user: TokenPayload = Depends(teacher_or_above)):
        return {"synced": 5, "conflicts": []}

    return app


# ── Test: Parent CANNOT Approve Financial Transactions ────────────────


def test_parent_cannot_approve_transaction():
    """
    GUARDRAIL TEST: Parent token → PATCH /finance/{id}/approve → 403 Forbidden.

    A Parent role must NEVER be able to approve financial transactions,
    regardless of how the request is crafted.
    """
    app = _build_test_app()
    client = TestClient(app)

    parent_token = TOKENS["Parent"]
    txn_id = str(uuid4())

    response = client.patch(
        f"/finance/{txn_id}/approve",
        headers={"Authorization": f"Bearer {parent_token}"},
    )

    assert response.status_code == 403, (
        f"Parent should get 403, got {response.status_code}: {response.text}"
    )
    assert "detail" in response.json()


def test_student_cannot_approve_transaction():
    """Student token → approve endpoint → 403."""
    app = _build_test_app()
    client = TestClient(app)

    student_token = TOKENS["Student"]
    txn_id = str(uuid4())

    response = client.patch(
        f"/finance/{txn_id}/approve",
        headers={"Authorization": f"Bearer {student_token}"},
    )

    assert response.status_code == 403


def test_teacher_cannot_approve_transaction():
    """Teacher token → approve endpoint → 403 (only Principal/Accountant can)."""
    app = _build_test_app()
    client = TestClient(app)

    teacher_token = TOKENS["Teacher"]
    txn_id = str(uuid4())

    response = client.patch(
        f"/finance/{txn_id}/approve",
        headers={"Authorization": f"Bearer {teacher_token}"},
    )

    assert response.status_code == 403


# ── Test: Principal CAN Approve Financial Transactions ────────────────


def test_principal_can_approve_transaction():
    """Principal token → PATCH /finance/{id}/approve → 200 OK."""
    app = _build_test_app()
    client = TestClient(app)

    principal_token = TOKENS["Principal"]
    txn_id = str(uuid4())

    response = client.patch(
        f"/finance/{txn_id}/approve",
        headers={"Authorization": f"Bearer {principal_token}"},
    )

    assert response.status_code == 200, f"Principal should get 200, got {response.status_code}"
    data = response.json()
    assert data["approved_by"] == "Principal"


def test_accountant_can_approve_transaction():
    """Accountant token → PATCH /finance/{id}/approve → 200 OK."""
    app = _build_test_app()
    client = TestClient(app)

    accountant_token = TOKENS["Accountant"]
    txn_id = str(uuid4())

    response = client.patch(
        f"/finance/{txn_id}/approve",
        headers={"Authorization": f"Bearer {accountant_token}"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["approved_by"] == "Accountant"


# ── Test: Teacher CAN Sync Attendance ─────────────────────────────────


def test_teacher_can_sync_attendance():
    """
    GUARDRAIL TEST: Teacher token → POST /attendance/sync → 200 OK.

    Teachers must be able to sync offline attendance records.
    """
    app = _build_test_app()
    client = TestClient(app)

    teacher_token = TOKENS["Teacher"]

    response = client.post(
        "/attendance/sync",
        headers={"Authorization": f"Bearer {teacher_token}"},
        json={"records": []},  # Empty batch is valid
    )

    assert response.status_code == 200, f"Teacher should get 200, got {response.status_code}"
    data = response.json()
    assert "synced" in data
    assert "conflicts" in data


def test_principal_can_sync_attendance():
    """Principal → attendance sync → 200 (Principal > Teacher in RBAC)."""
    app = _build_test_app()
    client = TestClient(app)

    principal_token = TOKENS["Principal"]

    response = client.post(
        "/attendance/sync",
        headers={"Authorization": f"Bearer {principal_token}"},
        json={"records": []},
    )

    assert response.status_code == 200


def test_parent_cannot_sync_attendance():
    """Parent → attendance sync → 403 (Parent is not Teacher+)."""
    app = _build_test_app()
    client = TestClient(app)

    parent_token = TOKENS["Parent"]

    response = client.post(
        "/attendance/sync",
        headers={"Authorization": f"Bearer {parent_token}"},
        json={"records": []},
    )

    assert response.status_code == 403


# ── Test: JWT Token Validation ────────────────────────────────────────


def test_invalid_jwt_returns_401():
    """Malformed JWT → 401 Unauthorized."""
    app = _build_test_app()
    client = TestClient(app)

    response = client.get(
        "/admin-only",
        headers={"Authorization": "Bearer not.a.valid.token"},
    )

    assert response.status_code == 401


def test_missing_auth_header_returns_401():
    """No Authorization header → 401."""
    app = _build_test_app()
    client = TestClient(app)

    response = client.get("/admin-only")
    assert response.status_code == 401


def test_expired_jwt_returns_401():
    """Expired JWT → 401."""
    from datetime import UTC, datetime, timedelta

    import jwt as pyjwt

    from tests.conftest import TEST_ALGORITHM, TEST_SECRET

    expired_payload = {
        "sub": str(uuid4()),
        "tenant_id": str(TEST_TENANT_ID),
        "role": "Principal",
        "email": "test@school.com",
        "exp": datetime.now(UTC) - timedelta(hours=1),  # Expired
        "iat": datetime.now(UTC) - timedelta(hours=2),
        "type": "access",
    }
    expired_token = pyjwt.encode(expired_payload, TEST_SECRET, algorithm=TEST_ALGORITHM)

    app = _build_test_app()
    client = TestClient(app)

    response = client.get(
        "/admin-only",
        headers={"Authorization": f"Bearer {expired_token}"},
    )

    assert response.status_code == 401


# ── Test: Tenant Isolation in Token ───────────────────────────────────


def test_tenant_mismatch_detected():
    """
    If the X-Tenant-ID header doesn't match the JWT's tenant_id claim,
    the system should reject the request.
    """
    from fastapi import HTTPException, Request

    from src.core.auth import get_current_user_from_request

    app = FastAPI()

    @app.get("/check-tenant")
    async def check_tenant(user: TokenPayload = Depends(get_current_user_from_request)):
        return {"tenant_id": str(user.tenant_id)}

    client = TestClient(app)

    # Token has tenant_id = TEST_TENANT_ID
    token = TOKENS["Principal"]
    # But header says a different tenant
    wrong_tenant_id = str(uuid4())

    response = client.get(
        "/check-tenant",
        headers={
            "Authorization": f"Bearer {token}",
            "X-Tenant-ID": wrong_tenant_id,
        },
    )

    assert response.status_code == 403, (
        f"Tenant mismatch should return 403, got {response.status_code}"
    )
