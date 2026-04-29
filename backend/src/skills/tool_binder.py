"""
Tool/Skill Binder — LLM Function Calling Registry.

Maps ASMS backend skills to Gemini function-calling tool definitions.
Each skill has:
1. A Gemini-compatible tool schema (name, description, parameters)
2. A Python handler function that executes the skill

The Supervisor Agent uses this registry to:
- Present available tools to the LLM
- Route LLM tool_calls to the correct Python handler
- Return tool results back to the LLM for final response generation
"""

import json
import logging
from typing import Any, Callable

from google.genai import types

from src.core.config import Settings
from src.core.llm import GeminiClient, LLMResponse, build_tool

logger = logging.getLogger(__name__)


# ── Tool Definitions ────────────────────────────────────────────────────

def get_all_tools(settings: Settings) -> list[types.Tool]:
    """
    Return all available tools for the Supervisor Agent.

    These are presented to the LLM during function calling.
    """
    return [
        _tool_query_database(),
        _tool_get_attendance(),
        _tool_list_students(),
        _tool_create_transaction(),
        _tool_search_vector_context(),
    ]


def _tool_query_database() -> types.Tool:
    """Read-only SQL analytics query."""
    return build_tool(
        name="query_database",
        description=(
            "Execute a read-only SQL query against the school database. "
            "Use this to answer analytical questions about attendance, "
            "students, fees, or any other school data. Only SELECT queries "
            "are allowed — no INSERT, UPDATE, or DELETE. The query must "
            "include 'WHERE tenant_id = :tenant_id' to scope results to "
            "the current school."
        ),
        parameters={
            "type": "object",
            "properties": {
                "sql": {
                    "type": "string",
                    "description": (
                        "The SELECT SQL query. Must include "
                        "WHERE tenant_id = :tenant_id for data isolation."
                    ),
                },
            },
            "required": ["sql"],
        },
    )


def _tool_get_attendance() -> types.Tool:
    """Get attendance records for a student, class, or date range."""
    return build_tool(
        name="get_attendance",
        description=(
            "Retrieve attendance records for a specific student, an entire "
            "class, or a date range. Use this when the user asks about "
            "attendance trends, a specific student's attendance, or class-wide "
            "attendance patterns."
        ),
        parameters={
            "type": "object",
            "properties": {
                "student_id": {
                    "type": "string",
                    "description": "UUID of the student (optional — omit for class-wide queries)",
                },
                "class_name": {
                    "type": "string",
                    "description": "Class name like 'Class 10' (optional)",
                },
                "from_date": {
                    "type": "string",
                    "description": "Start date in YYYY-MM-DD format (optional)",
                },
                "to_date": {
                    "type": "string",
                    "description": "End date in YYYY-MM-DD format (optional)",
                },
            },
        },
    )


def _tool_list_students() -> types.Tool:
    """List students in a class/section."""
    return build_tool(
        name="list_students",
        description=(
            "List all students in a specific class and section. Use this when "
            "the user asks about class rosters, student lists, or needs to "
            "identify students in a particular class."
        ),
        parameters={
            "type": "object",
            "properties": {
                "class_name": {
                    "type": "string",
                    "description": "Class name like 'Class 10'",
                },
                "section": {
                    "type": "string",
                    "description": "Section letter like 'A' or 'B'",
                },
            },
            "required": ["class_name"],
        },
    )


def _tool_create_transaction() -> types.Tool:
    """Queue a financial transaction for HITL approval."""
    return build_tool(
        name="create_transaction",
        description=(
            "Queue a financial transaction (fee, salary, expense) for human "
            "approval. This does NOT execute the transaction immediately — "
            "it creates a pending approval record that a Principal or "
            "Accountant must review. Use this when a fee waiver, payment, "
            "or expense needs to be recorded."
        ),
        parameters={
            "type": "object",
            "properties": {
                "user_id": {
                    "type": "string",
                    "description": "UUID of the user this transaction relates to",
                },
                "amount": {
                    "type": "number",
                    "description": "Transaction amount (positive number)",
                },
                "type": {
                    "type": "string",
                    "enum": ["FeeCollection", "SalaryPayment", "Expense"],
                    "description": "Type of financial transaction",
                },
                "reason": {
                    "type": "string",
                    "description": "Explanation for the transaction",
                },
            },
            "required": ["user_id", "amount", "type"],
        },
    )


def _tool_search_vector_context() -> types.Tool:
    """Semantic search over curriculum/policies in Qdrant vector database."""
    return build_tool(
        name="search_vector_context",
        description=(
            "Search the school's curriculum documents, policies, and guidelines "
            "using semantic (meaning-based) search. Use this to find relevant "
            "curriculum content for lesson planning, creating assessments, "
            "or answering questions about what topics are covered in specific "
            "classes. This searches official curriculum documents — not student data."
        ),
        parameters={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Natural language search query (e.g., 'Class 10 Biology topics')",
                },
                "content_type": {
                    "type": "string",
                    "enum": ["Curriculum", "Policy", "Rule"],
                    "description": "Filter by document type (optional)",
                },
                "top_k": {
                    "type": "integer",
                    "description": "Number of results to return (default: 3, max: 10)",
                    "default": 3,
                },
            },
            "required": ["query"],
        },
    )


# ── Tool Handlers ────────────────────────────────────────────────────────

# Map tool names to their Python handler functions.
# Each handler receives (tool_args: dict, tenant_id: str, db_session) and returns a dict.

async def handle_query_database(args: dict, tenant_id: str, db_session: Any) -> dict:
    """Execute a read-only SQL query with sanitization."""
    from sqlalchemy import text

    from src.skills.db_query import SQLSecurityError, sanitize_sql

    sql = args.get("sql", "")
    try:
        safe_sql = sanitize_sql(sql)
    except SQLSecurityError as e:
        return {"error": str(e)}

    # Ensure tenant isolation
    params = {"tenant_id": tenant_id}
    result = await db_session.execute(text(safe_sql), params)
    rows = [dict(row._mapping) for row in result.mappings()]

    return {"rows": rows, "count": len(rows)}


async def handle_get_attendance(args: dict, tenant_id: str, db_session: Any) -> dict:
    """Retrieve attendance records."""
    from sqlalchemy import and_, select

    from src.models import AttendanceRecord

    query = select(AttendanceRecord).where(
        AttendanceRecord.tenant_id == tenant_id
    )

    if args.get("student_id"):
        query = query.where(AttendanceRecord.student_id == args["student_id"])
    if args.get("from_date"):
        query = query.where(AttendanceRecord.date >= args["from_date"])
    if args.get("to_date"):
        query = query.where(AttendanceRecord.date <= args["to_date"])

    query = query.order_by(AttendanceRecord.date.desc()).limit(100)
    result = await db_session.execute(query)
    records = list(result.scalars().all())

    return {
        "records": [
            {
                "student_id": str(r.student_id),
                "date": str(r.date),
                "status": r.status,
                "is_synced": r.is_synced,
            }
            for r in records
        ],
        "count": len(records),
    }


async def handle_list_students(args: dict, tenant_id: str, db_session: Any) -> dict:
    """List students in a class/section."""
    from sqlalchemy import and_, select

    from src.models import Student

    query = select(Student).where(
        and_(
            Student.tenant_id == tenant_id,
            Student.class_name == args["class_name"],
        )
    )

    if args.get("section"):
        query = query.where(Student.section == args["section"])

    query = query.order_by(Student.full_name)
    result = await db_session.execute(query)
    students = list(result.scalars().all())

    return {
        "students": [
            {
                "id": str(s.id),
                "student_id": s.student_id,
                "full_name": s.full_name,
                "class_name": s.class_name,
                "section": s.section,
            }
            for s in students
        ],
        "count": len(students),
    }


async def handle_create_transaction(args: dict, tenant_id: str, db_session: Any) -> dict:
    """Queue a financial transaction for HITL approval."""
    from src.models import Transaction

    record = Transaction(
        tenant_id=tenant_id,
        user_id=args["user_id"],
        amount=args["amount"],
        type=args["type"],
        status="QueuedForApproval",
        approval_status="PendingApproval",
        reason=args.get("reason"),
    )
    db_session.add(record)
    await db_session.flush()

    return {
        "transaction_id": str(record.id),
        "status": "QueuedForApproval",
        "message": "Transaction queued for human approval",
    }


async def handle_search_vector_context(args: dict, tenant_id: str, db_session: Any) -> dict:
    """Semantic search over curriculum/policies in Qdrant."""
    from src.core.config import get_settings
    from src.skills.vector_search import search_vector_context, VectorSearchError

    query = args.get("query", "")
    content_type = args.get("content_type")
    top_k = args.get("top_k", 3)

    try:
        settings = get_settings()
        result = await search_vector_context(
            query=query,
            tenant_id=tenant_id,
            settings=settings,
            content_type=content_type,
            top_k=top_k,
        )
        return result
    except VectorSearchError as e:
        logger.warning(f"Vector search failed: {e}")
        return {
            "results": [],
            "count": 0,
            "query": query,
            "error": str(e),
        }
    except Exception as e:
        logger.error(f"Unexpected error in vector search handler: {e}")
        return {
            "results": [],
            "count": 0,
            "query": query,
            "error": "Vector search service unavailable",
        }


# Handler registry: tool_name → async function
TOOL_HANDLERS: dict[str, Callable] = {
    "query_database": handle_query_database,
    "get_attendance": handle_get_attendance,
    "list_students": handle_list_students,
    "create_transaction": handle_create_transaction,
    "search_vector_context": handle_search_vector_context,
}
