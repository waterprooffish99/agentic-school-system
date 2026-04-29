"""
ASMS Multi-Tenant JWT Authentication.

Provides token creation, verification, and extraction utilities.
All tokens embed tenant_id and role for downstream RBAC enforcement.
"""

from datetime import UTC, datetime, timedelta
from enum import Enum
from typing import Optional
from uuid import UUID

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import (
    ExpiredSignatureError,
    ImmatureSignatureError,
    InvalidAudienceError,
    InvalidIssuerError,
    InvalidTokenError,
)

from src.core.config import Settings, get_settings


class UserRole(str, Enum):
    """The 6 ASMS user roles."""

    SUPER_ADMIN = "SuperAdmin"
    PRINCIPAL = "Principal"
    TEACHER = "Teacher"
    ACCOUNTANT = "Accountant"
    PARENT = "Parent"
    STUDENT = "Student"


class AuthErrorDetail(str, Enum):
    INVALID_TOKEN = "invalid_token"
    EXPIRED_TOKEN = "expired_token"
    MISSING_TENANT = "missing_tenant"
    INVALID_CLAIMS = "invalid_claims"


# FastAPI OAuth2 scheme (Bearer token from Authorization header)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/v1/auth/login")


class TokenPayload:
    """Structured representation of a decoded JWT."""

    def __init__(
        self,
        user_id: UUID,
        tenant_id: UUID,
        role: UserRole,
        email: str,
        sub: Optional[str] = None,
    ):
        self.user_id = user_id
        self.tenant_id = tenant_id
        self.role = role
        self.email = email
        self.sub = sub  # standard JWT "sub" claim


def create_access_token(
    *,
    user_id: UUID,
    tenant_id: UUID,
    role: UserRole,
    email: str,
    settings: Settings,
    expires_delta: Optional[timedelta] = None,
) -> str:
    """
    Create a JWT access token with tenant and role claims.

    The token embeds tenant_id for multi-tenant isolation and
    role for downstream RBAC middleware enforcement.
    """
    if expires_delta is None:
        expires_delta = timedelta(minutes=settings.jwt_access_token_expire_minutes)

    expire = datetime.now(UTC) + expires_delta

    payload = {
        "sub": str(user_id),
        "tenant_id": str(tenant_id),
        "role": role.value,
        "email": email,
        "exp": expire,
        "iat": datetime.now(UTC),
        "type": "access",
    }

    return jwt.encode(
        payload,
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )


def create_refresh_token(
    *,
    user_id: UUID,
    tenant_id: UUID,
    settings: Settings,
    expires_delta: Optional[timedelta] = None,
) -> str:
    """
    Create a JWT refresh token (minimal claims, longer expiry).
    """
    if expires_delta is None:
        expires_delta = timedelta(days=settings.jwt_refresh_token_expire_days)

    expire = datetime.now(UTC) + expires_delta

    payload = {
        "sub": str(user_id),
        "tenant_id": str(tenant_id),
        "exp": expire,
        "iat": datetime.now(UTC),
        "type": "refresh",
    }

    return jwt.encode(
        payload,
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )


def decode_token(
    token: str,
    settings: Settings,
    expected_type: str = "access",
) -> TokenPayload:
    """
    Decode and validate a JWT, returning a structured TokenPayload.

    Raises HTTPException with specific error details on failure.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=AuthErrorDetail.INVALID_TOKEN.value,
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
        )
    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=AuthErrorDetail.EXPIRED_TOKEN.value,
            headers={"WWW-Authenticate": "Bearer"},
        ) from None
    except (
        ImmatureSignatureError,
        InvalidAudienceError,
        InvalidIssuerError,
        InvalidTokenError,
    ):
        raise credentials_exception

    token_type = payload.get("type")
    if token_type != expected_type:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=AuthErrorDetail.INVALID_CLAIMS.value,
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("sub")
    tenant_id = payload.get("tenant_id")
    role = payload.get("role")
    email = payload.get("email")

    if user_id is None or tenant_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=AuthErrorDetail.MISSING_TENANT.value,
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Access tokens must have role; refresh tokens may not
    role_enum = UserRole(role) if role and expected_type == "access" else None

    return TokenPayload(
        user_id=UUID(user_id),
        tenant_id=UUID(tenant_id),
        role=role_enum,  # type: ignore[arg-type]
        email=email or "",
        sub=user_id,
    )


# ── FastAPI Dependencies ─────────────────────────────────────────


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    settings: Settings = Depends(get_settings),
) -> TokenPayload:
    """
    FastAPI dependency: extract and validate access token from request.

    Use in any endpoint that requires an authenticated user:
        @router.get("/me")
        async def me(user: TokenPayload = Depends(get_current_user)):
            ...
    """
    return decode_token(token, settings, expected_type="access")


async def get_current_user_from_request(
    request: Request,
    settings: Settings = Depends(get_settings),
) -> TokenPayload:
    """
    Alternative: extract token from X-Tenant-ID + Authorization headers.

    Validates that the JWT tenant_id matches the X-Tenant-ID header
    for defense-in-depth multi-tenant isolation.
    """
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=AuthErrorDetail.INVALID_TOKEN.value,
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = auth_header.split(" ", 1)[1]
    payload = decode_token(token, settings, expected_type="access")

    # Cross-validate tenant header with JWT claim
    header_tenant = request.headers.get("X-Tenant-ID")
    if header_tenant and str(payload.tenant_id) != header_tenant:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tenant header does not match token tenant",
        )

    return payload
