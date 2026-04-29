"""
ASMS Authentication Router.

POST /v1/auth/login — authenticate user and return JWT tokens.

Validates email, password, and tenant_id against the database.
Returns access_token, refresh_token, and role for the frontend.
"""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.v1.schemas import LoginRequest, LoginResponse
from src.core.auth import UserRole, create_access_token, create_refresh_token
from src.core.config import Settings, get_settings
from src.database.session import get_db
from src.models import Tenant, User

router = APIRouter(prefix="/v1/auth", tags=["Authentication"])


def _verify_password(plain: str, hashed: str) -> bool:
    """
    Verify a plain-text password against the stored hash.

    For test data: supports `test_hash:$<sha256>` format.
    Production should use bcrypt/argon2 — this is a dev-friendly shim.
    """
    if hashed.startswith("test_hash:$"):
        import hashlib

        expected = hashed.split("$", 1)[1]
        return hashlib.sha256(plain.encode()).hexdigest() == expected
    # Fallback: direct comparison (for any future bcrypt hashes)
    return plain == hashed


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Authenticate user and return JWT tokens",
    description=(
        "Validates email, password, and tenant_id against the database.\n\n"
        "Returns an access token (short-lived), refresh token (long-lived), "
        "and the user's RBAC role for client-side routing.\n\n"
        "Raises 401 on invalid credentials or 404 if tenant doesn't exist."
    ),
    responses={
        401: {"description": "Invalid email or password"},
        404: {"description": "Tenant not found"},
    },
)
async def login(
    body: LoginRequest,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> LoginResponse:
    """
    Authenticate a user and return JWT tokens.

    1. Resolve tenant by UUID or domain slug
    2. Look up user by (tenant_id, email)
    3. Verify password
    4. Create access + refresh tokens
    5. Return tokens and role
    """
    # 1. Resolve tenant — accept UUID or domain slug
    tenant = None
    try:
        tenant_uuid = UUID(body.tenant_id)
        tenant_result = await db.execute(
            select(Tenant).where(Tenant.id == tenant_uuid)
        )
        tenant = tenant_result.scalar_one_or_none()
    except ValueError:
        # Not a UUID — try domain lookup
        tenant_result = await db.execute(
            select(Tenant).where(Tenant.domain == body.tenant_id)
        )
        tenant = tenant_result.scalar_one_or_none()

    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found",
        )

    tenant_id = tenant.id

    # 2. Look up user
    user_result = await db.execute(
        select(User).where(
            User.tenant_id == tenant_id,
            User.email == body.email,
        )
    )
    user = user_result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # 3. Verify password
    if not _verify_password(body.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # 4. Create tokens
    access_token = create_access_token(
        user_id=user.id,
        tenant_id=tenant_id,
        role=UserRole(user.role),
        email=user.email,
        settings=settings,
    )
    refresh_token = create_refresh_token(
        user_id=user.id,
        tenant_id=tenant_id,
        settings=settings,
    )

    # 5. Return response
    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        role=UserRole(user.role),
    )
