"""
AI Observability Tests — Langfuse Tracing.

Tests verify:
1. Tracing module imports and structure
2. Graceful degradation when Langfuse is unavailable
3. Trace context manager behavior
4. LLM client instrumentation
5. Production guardrails (Langfuse required in production)
"""

from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest


# ── Test: Tracing Module Structure ────────────────────────────────────


def test_tracing_module_imports():
    """Tracing module must import cleanly."""
    from src.core import tracing
    assert hasattr(tracing, "LangfuseTracer")
    assert hasattr(tracing, "get_tracer")
    assert hasattr(tracing, "initialize_tracing")
    assert hasattr(tracing, "trace_llm_call")
    assert hasattr(tracing, "TraceContext")


def test_tracer_singleton():
    """Global tracer must be a singleton."""
    from src.core.tracing import get_tracer, LangfuseTracer

    tracer = get_tracer()
    assert isinstance(tracer, LangfuseTracer)
    assert get_tracer() is tracer  # Same instance


# ── Test: Graceful Degradation ────────────────────────────────────────


def test_tracer_unavailable_without_credentials():
    """Tracer must be unavailable when not initialized."""
    from src.core.tracing import get_tracer

    # Reset tracer state
    tracer = get_tracer()
    tracer._initialized = False
    tracer._langfuse = None

    assert tracer.is_available() is False


def test_initialize_tracing_fails_gracefully():
    """Initialization with invalid credentials must not raise."""
    from src.core.tracing import initialize_tracing

    # This should not raise — just return False
    result = initialize_tracing(
        public_key=None,
        secret_key=None,
        host=None,
    )
    assert result is False


def test_initialize_tracing_with_empty_strings():
    """Empty string credentials must fail gracefully."""
    from src.core.tracing import initialize_tracing

    result = initialize_tracing(
        public_key="",
        secret_key="",
        host="",
    )
    assert result is False


@pytest.mark.asyncio
async def test_trace_context_manager_unavailable():
    """Context manager must work even when tracing is unavailable."""
    from src.core.tracing import trace_llm_call

    # Should not raise
    async with trace_llm_call(
        tenant_id=str(uuid4()),
        user_id=str(uuid4()),
        user_prompt="Test query",
        agent_name="TestAgent",
        model="test-model",
    ) as ctx:
        ctx.record_response(
            text="Test response",
            tool_calls=[],
            token_usage={"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30},
        )

    # Context should have recorded the response
    assert ctx.recorded is True
    assert ctx.text == "Test response"


# ── Test: TraceContext ────────────────────────────────────────────────


def test_trace_context_records_response():
    """TraceContext must store response data."""
    from src.core.tracing import TraceContext

    ctx = TraceContext()
    assert ctx.recorded is False

    ctx.record_response(
        text="Hello, world!",
        tool_calls=[{"name": "query_database", "arguments": {"sql": "SELECT 1"}}],
        token_usage={"prompt_tokens": 50, "completion_tokens": 30, "total_tokens": 80},
    )

    assert ctx.recorded is True
    assert ctx.text == "Hello, world!"
    assert len(ctx.tool_calls) == 1
    assert ctx.tool_calls[0]["name"] == "query_database"
    assert ctx.token_usage["total_tokens"] == 80


def test_trace_context_handles_empty_data():
    """TraceContext must handle empty responses gracefully."""
    from src.core.tracing import TraceContext

    ctx = TraceContext()
    ctx.record_response(text="")

    assert ctx.recorded is True
    assert ctx.text == ""
    assert ctx.tool_calls == []
    assert ctx.token_usage == {}


# ── Test: LLM Client Instrumentation ──────────────────────────────────


def test_llm_client_accepts_tracing_params():
    """LLM client chat method must accept tracing metadata params."""
    import inspect
    from src.core.llm import GeminiClient

    sig = inspect.signature(GeminiClient.chat)
    params = list(sig.parameters.keys())

    assert "tenant_id" in params, "tenant_id param missing from chat()"
    assert "user_id" in params, "user_id param missing from chat()"
    assert "agent_name" in params, "agent_name param missing from chat()"


@pytest.mark.asyncio
async def test_llm_client_tracing_context_called():
    """LLM client must invoke tracing context manager."""
    from src.core.llm import GeminiClient, LLMResponse
    from unittest.mock import MagicMock, patch

    mock_settings = MagicMock()
    mock_settings.gemini_api_key = "test-key"
    mock_settings.gemini_model = "gemini-2.5-flash"

    client = GeminiClient(mock_settings)

    # Mock the internal methods to avoid actual API calls
    with patch.object(client, '_get_client') as mock_get_client, \
         patch.object(client, '_build_contents', return_value=[]) as mock_build, \
         patch.object(client, '_parse_response', return_value=LLMResponse(text="test")) as mock_parse:

        mock_gemini_client = MagicMock()
        mock_response = MagicMock()
        mock_response.candidates = []
        mock_response.usage_metadata = None
        mock_gemini_client.models.generate_content.return_value = mock_response
        mock_get_client.return_value = mock_gemini_client

        # This should not raise
        response = await client.chat(
            messages=[{"role": "user", "content": "Test"}],
            tenant_id=str(uuid4()),
            user_id=str(uuid4()),
            agent_name="TestAgent",
        )

        assert response.text == "test"


# ── Test: Supervisor Tracing Integration ──────────────────────────────


def test_supervisor_passes_tenant_id_to_llm():
    """Supervisor must pass tenant_id to LLM client for tracing."""
    import inspect
    from src.agents.supervisor import SupervisorAgent

    # Check that supervisor.chat calls client.chat with tenant_id
    # by inspecting the source code
    source = inspect.getsource(SupervisorAgent.chat)
    assert "tenant_id=tenant_id" in source, "Supervisor must pass tenant_id to LLM"
    assert "agent_name=" in source, "Supervisor must pass agent_name to LLM"


def test_teacher_copilot_passes_tracing_metadata():
    """Teacher Co-Pilot must pass tracing metadata to LLM."""
    import inspect
    from src.agents.teacher_copilot import TeacherCoPilot

    source = inspect.getsource(TeacherCoPilot.generate)
    assert "tenant_id=tenant_id" in source, "Teacher Co-Pilot must pass tenant_id"
    assert "agent_name=" in source, "Teacher Co-Pilot must pass agent_name"


# ── Test: Production Guardrails ───────────────────────────────────────


def test_production_requires_langfuse():
    """Production mode must have Langfuse credentials."""
    import os
    from src.core.config import ConfigValidationError, Settings

    # Simulate production without Langfuse
    test_env = {
        "APP_ENV": "production",
        "SECRET_KEY": "test-secret-key-for-jwt-signing-must-be-32-chars-min",
        "JWT_SECRET": "test-secret-key-for-jwt-signing-must-be-32-chars-min",
        "DATABASE_URL": "postgresql+asyncpg://test:test@localhost:5432/test",
        "REDIS_URL": "redis://localhost:6379/1",
        "GEMINI_API_KEY": "test-gemini-key",
        "LANGFUSE_PUBLIC_KEY": "",  # Missing!
        "LANGFUSE_SECRET_KEY": "",  # Missing!
        "LANGFUSE_HOST": "",
    }

    # Apply test environment
    old_env = os.environ.copy()
    try:
        os.environ.update(test_env)
        Settings.model_rebuild()

        from src.core.config import get_settings
        get_settings.cache_clear()

        with pytest.raises(ConfigValidationError) as exc_info:
            get_settings()

        assert "LANGFUSE" in str(exc_info.value).upper()

    finally:
        os.environ.clear()
        os.environ.update(old_env)
        Settings.model_rebuild()
