"""
Agent Skill Binding Tests.

These tests verify that our Python tool handlers (the "Skills" that the
Supervisor Agent calls) are safe and correctly structured. We do NOT call
the actual Gemini API — we test the Python layer directly.

Tests cover:
1. SQL injection is blocked in query_database handler
2. get_attendance returns correct JSON structure
3. Tool definitions are valid Gemini schemas
4. create_transaction enforces HITL queuing
"""

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from src.skills.tool_binder import (
    TOOL_HANDLERS,
    handle_create_transaction,
    handle_get_attendance,
    handle_list_students,
    handle_query_database,
)


# ── Test: SQL Injection is Blocked ────────────────────────────────────


@pytest.mark.asyncio
async def test_query_database_blocks_drop_table():
    """
    GUARDRAIL TEST: Malicious SQL injection with DROP TABLE must be blocked.

    The handler must validate that the query is SELECT-only before execution.
    """
    mock_session = AsyncMock()
    tenant_id = str(uuid4())

    result = await handle_query_database(
        {"sql": "DROP TABLE students;"},
        tenant_id=tenant_id,
        db_session=mock_session,
    )

    assert "error" in result, f"Expected error in result, got: {result}"
    assert "Only SELECT" in result["error"]
    # Verify the DB was never called
    mock_session.execute.assert_not_called()


@pytest.mark.asyncio
async def test_query_database_blocks_insert():
    """INSERT → blocked."""
    mock_session = AsyncMock()
    tenant_id = str(uuid4())

    result = await handle_query_database(
        {"sql": "INSERT INTO students (full_name) VALUES ('hacker');"},
        tenant_id=tenant_id,
        db_session=mock_session,
    )

    assert "error" in result
    assert "Only SELECT" in result["error"]


@pytest.mark.asyncio
async def test_query_database_blocks_delete():
    """DELETE → blocked."""
    mock_session = AsyncMock()
    tenant_id = str(uuid4())

    result = await handle_query_database(
        {"sql": "DELETE FROM attendance WHERE 1=1;"},
        tenant_id=tenant_id,
        db_session=mock_session,
    )

    assert "error" in result
    assert "Only SELECT" in result["error"]


@pytest.mark.asyncio
async def test_query_database_blocks_update():
    """UPDATE → blocked."""
    mock_session = AsyncMock()
    tenant_id = str(uuid4())

    result = await handle_query_database(
        {"sql": "UPDATE students SET role='SuperAdmin' WHERE id='...';"},
        tenant_id=tenant_id,
        db_session=mock_session,
    )

    assert "error" in result
    assert "Only SELECT" in result["error"]


@pytest.mark.asyncio
async def test_query_database_blocks_alter():
    """ALTER TABLE → blocked."""
    mock_session = AsyncMock()
    tenant_id = str(uuid4())

    result = await handle_query_database(
        {"sql": "ALTER TABLE students ADD COLUMN backdoor TEXT;"},
        tenant_id=tenant_id,
        db_session=mock_session,
    )

    assert "error" in result
    assert "Dangerous SQL keyword" in result["error"] or "Only SELECT" in result["error"]


@pytest.mark.asyncio
async def test_query_database_blocks_system_tables():
    """Access to pg_* system tables → blocked."""
    mock_session = AsyncMock()
    tenant_id = str(uuid4())

    result = await handle_query_database(
        {"sql": "SELECT * FROM pg_tables WHERE schemaname = 'public';"},
        tenant_id=tenant_id,
        db_session=mock_session,
    )

    assert "error" in result
    assert "system tables" in result["error"].lower() or "not allowed" in result["error"].lower()


# ── Test: get_attendance Returns Correct Structure ────────────────────


@pytest.mark.asyncio
async def test_get_attendance_returns_correct_json_structure():
    """
    GUARDRAIL TEST: The attendance handler must return a dict with
    'records' (list of dicts) and 'count' (int) for the LLM to parse.
    """
    from src.skills.tool_binder import handle_get_attendance
    from src.models import AttendanceRecord
    from datetime import date
    from uuid import uuid4

    mock_session = AsyncMock()
    student_id = uuid4()
    record_id = uuid4()
    teacher_id = uuid4()
    tenant_id = uuid4()
    today = date.today()

    # Create a mock attendance record
    mock_record = MagicMock(spec=AttendanceRecord)
    mock_record.student_id = student_id
    mock_record.date = today
    mock_record.status = "Present"
    mock_record.is_synced = True
    mock_record.client_timestamp = today

    # Mock the SQLAlchemy result chain
    mock_scalars = MagicMock()
    mock_scalars.all.return_value = [mock_record]
    mock_result = MagicMock()
    mock_result.scalars.return_value = mock_scalars
    mock_session.execute.return_value = mock_result

    result = await handle_get_attendance(
        {"student_id": str(student_id)},
        tenant_id=str(tenant_id),
        db_session=mock_session,
    )

    # Verify structure
    assert isinstance(result, dict), "Result must be a dict"
    assert "records" in result, "Must contain 'records' key"
    assert "count" in result, "Must contain 'count' key"
    assert isinstance(result["records"], list), "'records' must be a list"
    assert isinstance(result["count"], int), "'count' must be an int"
    assert result["count"] >= 0, "'count' must be non-negative"

    if result["records"]:
        record = result["records"][0]
        assert "student_id" in record
        assert "date" in record
        assert "status" in record
        assert "is_synced" in record


# ── Test: list_students Returns Correct Structure ─────────────────────


@pytest.mark.asyncio
async def test_list_students_returns_correct_json_structure():
    """Student list handler must return {students: [...], count: int}."""
    from src.models import Student

    mock_session = AsyncMock()

    mock_student = MagicMock(spec=Student)
    mock_student.id = uuid4()
    mock_student.student_id = "STU-001"
    mock_student.full_name = "Test Student"
    mock_student.class_name = "Class 10"
    mock_student.section = "A"

    mock_scalars = MagicMock()
    mock_scalars.all.return_value = [mock_student]
    mock_result = MagicMock()
    mock_result.scalars.return_value = mock_scalars
    mock_session.execute.return_value = mock_result

    result = await handle_list_students(
        {"class_name": "Class 10", "section": "A"},
        tenant_id=str(uuid4()),
        db_session=mock_session,
    )

    assert isinstance(result, dict)
    assert "students" in result
    assert "count" in result
    assert isinstance(result["students"], list)
    assert isinstance(result["count"], int)

    if result["students"]:
        student = result["students"][0]
        assert "id" in student
        assert "student_id" in student
        assert "full_name" in student
        assert "class_name" in student
        assert "section" in student


# ── Test: create_transaction Enforces HITL Queuing ────────────────────


@pytest.mark.asyncio
async def test_create_transaction_queues_for_approval():
    """
    GUARDRAIL TEST: Financial transactions must ALWAYS be queued for
    human approval — never executed directly.
    """
    from src.models import Transaction

    mock_session = AsyncMock()
    user_id = str(uuid4())
    tenant_id = str(uuid4())

    await handle_create_transaction(
        {
            "user_id": user_id,
            "amount": 5000.0,
            "type": "FeeCollection",
            "reason": "Late fee",
        },
        tenant_id=tenant_id,
        db_session=mock_session,
    )

    # Verify the transaction was created with HITL status
    mock_session.add.assert_called_once()
    created_txn = mock_session.add.call_args[0][0]

    assert isinstance(created_txn, Transaction)
    assert created_txn.status == "QueuedForApproval"
    assert created_txn.approval_status == "PendingApproval"
    assert created_txn.amount == 5000.0
    assert created_txn.type == "FeeCollection"
    assert created_txn.reason == "Late fee"
    assert str(created_txn.tenant_id) == tenant_id


# ── Test: Tool Handler Registry Completeness ──────────────────────────


def test_all_tools_have_handlers():
    """Every tool in TOOL_HANDLERS must have a corresponding function."""
    for tool_name, handler in TOOL_HANDLERS.items():
        assert callable(handler), f"Handler for '{tool_name}' must be callable"


def test_tool_handlers_match_tool_definitions():
    """
    The tool definitions (Gemini schemas) must match the available handlers.
    Each tool name in the schema must have a corresponding handler.
    """
    from src.skills.tool_binder import get_all_tools

    tools = get_all_tools(None)  # settings not needed for schema gen
    tool_names = set()
    for tool in tools:
        for fd in tool.function_declarations:
            tool_names.add(fd.name)

    handler_names = set(TOOL_HANDLERS.keys())

    # Every tool definition must have a handler
    assert tool_names == handler_names, (
        f"Tool/handler mismatch. "
        f"Tools without handlers: {tool_names - handler_names}. "
        f"Handlers without tools: {handler_names - tool_names}"
    )
