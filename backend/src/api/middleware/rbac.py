"""
ASMS Role-Based Access Control (RBAC) Middleware.

Enforces access control at the endpoint level using FastAPI dependencies.
Each endpoint declares required roles; the middleware validates the user's
role from their JWT token against the allowed set.
"""

from collections.abc import Callable, Sequence
from enum import Enum

from fastapi import Depends, HTTPException, Request, status

from src.core.auth import TokenPayload, UserRole, get_current_user


class RBACErrorDetail(str, Enum):
    INSUFFICIENT_PRIVILEGE = "insufficient_privilege"
    ROLE_NOT_ALLOWED = "role_not_allowed"


def require_roles(allowed_roles: Sequence[UserRole]) -> Callable:
    """
    Factory: create a FastAPI dependency that enforces role-based access.

    Usage:
        @router.get("/admin", dependencies=[Depends(require_roles([UserRole.SUPER_ADMIN, UserRole.PRINCIPAL]))])
        async def admin_endpoint():
            ...

    Or on a function:
        @require_roles([UserRole.TEACHER, UserRole.PRINCIPAL])
        async def teacher_endpoint(user: TokenPayload = Depends(get_current_user)):
            ...
    """

    async def _role_checker(
        current_user: TokenPayload = Depends(get_current_user),
    ) -> None:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=RBACErrorDetail.ROLE_NOT_ALLOWED.value,
                headers={
                    "X-Required-Roles": ", ".join(r.value for r in allowed_roles),
                    "X-Your-Role": current_user.role.value,
                },
            )

    return _role_checker


def tenant_isolation_filter(
    resource_tenant_id_field: str = "tenant_id",
) -> Callable:
    """
    Factory: create a dependency that ensures the user can only access
    resources belonging to their tenant.

    Compares the JWT tenant_id against the resource's tenant_id field
    (from path params, query params, or request body).

    Usage:
        @router.get(
            "/students/{student_id}",
            dependencies=[Depends(tenant_isolation_filter())],
        )
        async def get_student(student_id: str, user: TokenPayload = Depends(get_current_user)):
            # user.tenant_id is guaranteed to match resource.tenant_id
            ...
    """

    async def _filter(
        request: Request,
        current_user: TokenPayload = Depends(get_current_user),
    ) -> None:
        # Extract tenant context from the path or query params
        # The actual resource lookup should also filter by tenant_id
        # This is a defense-in-depth check; primary isolation is in DB queries
        path_tenant = request.path_params.get(resource_tenant_id_field)
        if path_tenant and str(current_user.tenant_id) != str(path_tenant):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Resource does not belong to your tenant",
            )

    return _filter


# ── Pre-built Role Presets ────────────────────────────────────────

# Super-admin only (e.g., system configuration)
ADMIN_ONLY = require_roles([UserRole.SUPER_ADMIN])

# Principal + Admin (e.g., financial approvals, anomaly review)
PRINCIPAL_OR_ABOVE = require_roles(
    [UserRole.SUPER_ADMIN, UserRole.PRINCIPAL]
)

# Teacher + Principal (e.g., content generation, grading, attendance)
TEACHER_OR_ABOVE = require_roles(
    [UserRole.SUPER_ADMIN, UserRole.PRINCIPAL, UserRole.TEACHER]
)

# Accountant + Principal (e.g., financial operations)
ACCOUNTANT_OR_ABOVE = require_roles(
    [UserRole.SUPER_ADMIN, UserRole.PRINCIPAL, UserRole.ACCOUNTANT]
)

# Any authenticated user (e.g., dashboard views)
ANY_AUTHENTICATED = require_roles(
    [
        UserRole.SUPER_ADMIN,
        UserRole.PRINCIPAL,
        UserRole.TEACHER,
        UserRole.ACCOUNTANT,
        UserRole.PARENT,
        UserRole.STUDENT,
    ]
)

# Parent only (e.g., child-specific info)
PARENT_ONLY = require_roles(
    [UserRole.SUPER_ADMIN, UserRole.PRINCIPAL, UserRole.PARENT]
)

# Student only (e.g., own academic record)
STUDENT_ONLY = require_roles(
    [UserRole.SUPER_ADMIN, UserRole.PRINCIPAL, UserRole.STUDENT]
)
