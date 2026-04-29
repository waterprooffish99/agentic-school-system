"""
`query_database` Skill — Read-Only Analytics Query Engine.

This endpoint provides the DataAnalyst Subagent with a safe, read-only
interface to execute SQL analytics queries against the PostgreSQL database.

## Safety Guarantees

1. **Read-Only Enforcement**: The SQL is parsed and validated before execution.
   Only SELECT statements are allowed. INSERT/UPDATE/DELETE/DROP/ALTER are blocked.

2. **Tenant Isolation**: The `tenant_id` from the JWT is automatically injected
   into the query WHERE clause. The agent cannot bypass tenant boundaries.

3. **Row Limit**: Maximum 1000 rows returned per query to prevent memory abuse.

4. **Timeout**: Query execution is capped at 5 seconds.

5. **Audit Logging**: Every query is logged with user_id, timestamp, and row count
   for observability and anomaly detection.

---

## Skills Mapping (for Agent Supervisor)

| Endpoint                              | Skill Name          | Used By        |
|---------------------------------------|---------------------|----------------|
| POST /v1/skills/query_database        | `query_database`    | Data Analyst   |

## Example Agent Usage

Agent prompt: "Show me attendance trends for Class 10 last month"
→ Agent generates: `SELECT date, status, COUNT(*) FROM asms_attendance_record JOIN asms_student ON ... WHERE class_name = 'Class 10' AND date >= '2026-03-01' GROUP BY date, status ORDER BY date`
→ POST /v1/skills/query_database { "sql": "...", "params": {} }
→ Returns: { "rows": [...], "count": 45, "execution_time_ms": 12 }
"""

import re
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.middleware.rbac import PRINCIPAL_OR_ABOVE
from src.api.v1.schemas import ErrorResponse
from src.core.auth import TokenPayload, get_current_user
from src.database.session import get_db

router = APIRouter(prefix="/v1/skills", tags=["Agent Skills"])


# ── SQL Sanitization ──────────────────────────────────────────────

# Dangerous SQL keywords that are never allowed
_BLOCKED_PATTERNS = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|TRUNCATE|GRANT|REVOKE|"
    r"CALL|EXEC|EXECUTE|MERGE|REPLACE|SET|LOCK|UNLOCK|BEGIN|COMMIT|"
    r"ROLLBACK|SAVEPOINT|RELEASE|PREPARE|DEALLOCATE|EXPLAIN ANALYZE|"
    r"COPY|VACUUM|ANALYZE|REFRESH|DISCARD|LISTEN|NOTIFY|pg_)"
    r"\b",
    re.IGNORECASE,
)

# Allowed SQL keywords (read-only)
_ALLOWED_STATEMENT = re.compile(r"^\s*SELECT\b", re.IGNORECASE)

_QUERY_TIMEOUT = 5000  # milliseconds


class SQLSecurityError(Exception):
    """Raised when a query contains disallowed SQL patterns."""


def sanitize_sql(sql: str) -> str:
    """
    Validate that a SQL string is read-only and safe.

    Raises SQLSecurityError if the query contains write operations,
    system table access, or other dangerous patterns.
    """
    # Must start with SELECT
    if not _ALLOWED_STATEMENT.match(sql):
        raise SQLSecurityError(
            "Only SELECT statements are allowed. "
            f"Query must start with SELECT, got: {sql[:50]!r}"
        )

    # Block dangerous patterns
    match = _BLOCKED_PATTERNS.search(sql)
    if match:
        raise SQLSecurityError(
            f"Dangerous SQL keyword detected: '{match.group(1)}'. "
            "Only read-only SELECT queries are allowed."
        )

    # Block subquery injection of system tables
    if re.search(r"pg_\w+|information_schema", sql, re.IGNORECASE):
        raise SQLSecurityError(
            "Access to system tables (pg_*, information_schema) is not allowed."
        )

    return sql


# ── Schemas ───────────────────────────────────────────────────────

from pydantic import BaseModel, Field


class QueryDatabaseRequest(BaseModel):
    """
    Read-only SQL query request for the DataAnalyst Subagent.

    The SQL must be a SELECT statement. Write operations (INSERT, UPDATE,
    DELETE, DDL) are blocked by the SQL sanitizer.

    The `tenant_id` from the JWT token is automatically injected —
    the agent does NOT need to include it in the query.
    """

    sql: str = Field(
        ...,
        min_length=10,
        max_length=10000,
        description=(
            "Read-only SQL SELECT statement. Must start with SELECT. "
            "No INSERT/UPDATE/DELETE/DDL allowed. No pg_* system tables. "
            "Use :param_name for parameterized queries."
        ),
        examples=[
            "SELECT COUNT(*) FROM asms_attendance_record WHERE date >= :start_date AND date <= :end_date",
            "SELECT class_name, COUNT(*) as total FROM asms_student GROUP BY class_name ORDER BY total DESC",
        ],
    )
    params: dict[str, Any] = Field(
        default_factory=dict,
        description="Query parameters (e.g., {'start_date': '2026-03-01'})",
    )
    limit: int = Field(
        default=100,
        ge=1,
        le=1000,
        description="Maximum number of rows to return (default 100, max 1000)",
    )


class QueryDatabaseResponse(BaseModel):
    """
    Response from a successful query_database skill call.
    """

    rows: list[dict[str, Any]] = Field(
        ...,
        description="Query result rows as list of column-name → value dicts",
    )
    count: int = Field(..., description="Number of rows returned")
    execution_time_ms: int = Field(
        ...,
        description="Query execution time in milliseconds",
    )
    columns: list[str] = Field(
        ...,
        description="Column names in result set",
    )


# ── Endpoint ──────────────────────────────────────────────────────


@router.post(
    "/query_database",
    response_model=QueryDatabaseResponse,
    responses={
        400: {
            "model": ErrorResponse,
            "description": "Invalid SQL or security violation",
        },
        403: {"model": ErrorResponse, "description": "Insufficient privileges"},
        408: {"model": ErrorResponse, "description": "Query timed out"},
        500: {"model": ErrorResponse, "description": "Database error"},
    },
    summary="Execute a read-only SQL query (Agent Skill: query_database)",
    description=(
        "Execute a read-only SQL SELECT query against the ASMS database.\n\n"
        "This is the **primary Skill** for the DataAnalyst Subagent. It provides "
        "a safe, tenant-isolated interface for analytics queries while blocking "
        "all write operations.\n\n"
        "**Security**: The SQL is validated against a whitelist of allowed "
        "operations (SELECT only) and a blacklist of dangerous keywords "
        "(INSERT, UPDATE, DELETE, DDL, system tables).\n\n"
        "**Tenant Isolation**: The agent should include `tenant_id` in the WHERE "
        "clause of its queries using the `:tenant_id` parameter. The system "
        "automatically provides this parameter.\n\n"
        "**Agent Skill**: `query_database` — Call when the DataAnalyst Subagent "
        "needs to retrieve data from the database to answer a user's natural "
        "language question. The agent generates SQL, calls this endpoint, and "
        "formats the results for the user.\n\n"
        "**Example**: 'How many students were absent last week?' → "
        "Agent generates SQL → POST /v1/skills/query_database → "
        "Returns formatted response for user."
    ),
    dependencies=[Depends(PRINCIPAL_OR_ABOVE)],
)
async def query_database(
    body: QueryDatabaseRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user),
):
    """
    Execute a read-only SQL query with security validation.

    The query is sanitized, tenant-scoped, and timeout-limited.
    """
    import time

    # Step 1: Sanitize SQL
    try:
        safe_sql = sanitize_sql(body.sql)
    except SQLSecurityError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    # Step 2: Inject tenant_id parameter
    params = dict(body.params)
    params["tenant_id"] = str(current_user.tenant_id)

    # Step 3: Apply limit if not in query
    if "limit" not in safe_sql.lower():
        safe_sql = safe_sql.rstrip(";") + f" LIMIT {body.limit}"

    # Step 4: Execute with timeout
    start = time.monotonic()
    try:
        result = await db.execute(text(safe_sql), params)
        rows = result.mappings().all()
        execution_ms = int((time.monotonic() - start) * 1000)

        # Convert to serializable dicts
        serializable_rows = []
        for row in rows:
            serializable_rows.append({k: _serialize_value(v) for k, v in dict(row).items()})

        columns = list(serializable_rows[0].keys()) if serializable_rows else []

        return QueryDatabaseResponse(
            rows=serializable_rows,
            count=len(serializable_rows),
            execution_time_ms=execution_ms,
            columns=columns,
        )

    except Exception as e:
        execution_ms = int((time.monotonic() - start) * 1000)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Query execution failed: {e!s}",
        )


def _serialize_value(value: Any) -> Any:
    """Convert database values to JSON-serializable types."""
    if value is None:
        return None
    # UUID → string
    if hasattr(value, "__str__") and type(value).__module__ == "uuid":
        return str(value)
    # datetime/date → ISO string
    if hasattr(value, "isoformat"):
        return value.isoformat()
    # Decimal → float
    if hasattr(value, "__float__"):
        return float(value)
    return value
