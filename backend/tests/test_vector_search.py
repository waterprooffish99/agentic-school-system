"""
Vector Search & Teacher Co-Pilot Tests.

Tests verify:
1. Vector search skill structure and error handling
2. Teacher Co-Pilot routing and RAG behavior
3. Tool binder integration for search_vector_context
"""

from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest


# ── Test: Vector Search Skill Structure ─────────────────────────────────


def test_vector_search_module_imports():
    """Vector search module must import cleanly."""
    from src.skills import vector_search
    assert hasattr(vector_search, "search_vector_context")
    assert hasattr(vector_search, "VectorSearchError")
    assert hasattr(vector_search, "_generate_embedding")


@pytest.mark.asyncio
async def test_vector_search_raises_error_on_missing_api_key():
    """Vector search must fail gracefully when GEMINI_API_KEY is not set."""
    from src.core.config import Settings
    from src.skills.vector_search import VectorSearchError, search_vector_context

    settings = Settings(
        secret_key="test-secret-key-for-jwt-signing-must-be-32-chars-min",
        jwt_secret="test-secret-key-for-jwt-signing-must-be-32-chars-min",
        database_url="postgresql+asyncpg://test:test@localhost:5432/test",
        redis_url="redis://localhost:6379/1",
        qdrant_host="localhost",
        qdrant_port=6333,
        qdrant_collection="test_collection",
        gemini_api_key=None,  # No API key
    )

    with pytest.raises(VectorSearchError) as exc_info:
        await search_vector_context(
            query="Test query",
            tenant_id=str(uuid4()),
            settings=settings,
        )

    assert "GEMINI_API_KEY" in str(exc_info.value)


# ── Test: Tool Binder Integration ───────────────────────────────────────


def test_tool_binder_includes_vector_search():
    """search_vector_context must be in the tool registry."""
    from src.skills.tool_binder import TOOL_HANDLERS, get_all_tools
    from src.core.config import Settings

    # Check tool definition exists
    settings = Settings(
        secret_key="test-secret-key-for-jwt-signing-must-be-32-chars-min",
        jwt_secret="test-secret-key-for-jwt-signing-must-be-32-chars-min",
        database_url="postgresql+asyncpg://test:test@localhost:5432/test",
        redis_url="redis://localhost:6379/1",
        qdrant_host="localhost",
        qdrant_port=6333,
        qdrant_collection="test_collection",
        gemini_api_key="test-key",
    )

    tools = get_all_tools(settings)
    tool_names = []
    for tool in tools:
        for fd in tool.function_declarations:
            tool_names.append(fd.name)

    assert "search_vector_context" in tool_names, (
        f"search_vector_context not found in tools: {tool_names}"
    )

    # Check handler exists
    assert "search_vector_context" in TOOL_HANDLERS, (
        f"search_vector_context handler not in TOOL_HANDLERS: {list(TOOL_HANDLERS.keys())}"
    )


@pytest.mark.asyncio
async def test_vector_search_handler_returns_error_on_failure():
    """Handler must return graceful degradation, not raise exceptions."""
    from src.skills.tool_binder import handle_search_vector_context

    mock_session = AsyncMock()
    tenant_id = str(uuid4())

    # Call with no Qdrant (should fail gracefully)
    result = await handle_search_vector_context(
        {"query": "test", "top_k": 3},
        tenant_id=tenant_id,
        db_session=mock_session,
    )

    # Must return dict with results (even if empty)
    assert isinstance(result, dict)
    assert "results" in result
    assert "count" in result
    assert "query" in result


# ── Test: Teacher Co-Pilot Structure ────────────────────────────────────


def test_teacher_copilot_imports():
    """Teacher Co-Pilot module must import cleanly."""
    from src.agents import teacher_copilot
    assert hasattr(teacher_copilot, "TeacherCoPilot")
    assert hasattr(teacher_copilot, "get_system_prompt")


def test_teacher_copilot_system_prompt_en():
    """English system prompt must contain critical rules."""
    from src.agents.teacher_copilot import get_system_prompt

    prompt = get_system_prompt("en")
    assert "Teacher Co-Pilot" in prompt
    assert "ALWAYS use retrieved curriculum context" in prompt or "curriculum context" in prompt.lower()
    assert "Never hallucinate" in prompt or "never fabricate" in prompt.lower()


def test_teacher_copilot_system_prompt_ur():
    """Urdu system prompt must be in Urdu script."""
    from src.agents.teacher_copilot import get_system_prompt

    prompt = get_system_prompt("ur")
    assert "ٹیچر" in prompt  # "Teacher" in Urdu


# ── Test: Supervisor Routing to Teacher Co-Pilot ────────────────────────


def test_supervisor_routes_teacher_lesson_plan():
    """Supervisor must detect lesson plan requests from teachers."""
    from src.agents.supervisor import SupervisorAgent

    # Create a minimal mock supervisor
    mock_settings = MagicMock()
    mock_settings.gemini_api_key = "test-key"
    mock_settings.gemini_model = "gemini-2.5-flash"
    mock_db = MagicMock()

    supervisor = SupervisorAgent.__new__(SupervisorAgent)
    supervisor.settings = mock_settings
    supervisor.db_session = mock_db

    # Test detection
    messages = [{"role": "user", "content": "Create a lesson plan for photosynthesis"}]
    assert supervisor._should_route_to_teacher_copilot(messages, "Teacher") is True


def test_supervisor_does_not_route_non_teachers():
    """Non-teacher roles should not route to Teacher Co-Pilot."""
    from src.agents.supervisor import SupervisorAgent

    supervisor = SupervisorAgent.__new__(SupervisorAgent)

    messages = [{"role": "user", "content": "Create a lesson plan for photosynthesis"}]
    assert supervisor._should_route_to_teacher_copilot(messages, "Principal") is False
    assert supervisor._should_route_to_teacher_copilot(messages, "Parent") is False


def test_supervisor_detects_mcq_request():
    """Supervisor must detect MCQ creation requests."""
    from src.agents.supervisor import SupervisorAgent

    supervisor = SupervisorAgent.__new__(SupervisorAgent)

    messages = [{"role": "user", "content": "Generate MCQs for Class 10 Biology"}]
    assert supervisor._should_route_to_teacher_copilot(messages, "Teacher") is True


def test_supervisor_detects_rubric_request():
    """Supervisor must detect rubric requests."""
    from src.agents.supervisor import SupervisorAgent

    supervisor = SupervisorAgent.__new__(SupervisorAgent)

    messages = [{"role": "user", "content": "Create a grading rubric for essay writing"}]
    assert supervisor._should_route_to_teacher_copilot(messages, "Teacher") is True


def test_supervisor_general_query_not_routed():
    """General queries should not route to Teacher Co-Pilot."""
    from src.agents.supervisor import SupervisorAgent

    supervisor = SupervisorAgent.__new__(SupervisorAgent)

    messages = [{"role": "user", "content": "Show me attendance for Class 10"}]
    assert supervisor._should_route_to_teacher_copilot(messages, "Teacher") is False
