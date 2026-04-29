"""
ASMS AI Observability — Langfuse Tracing Integration.

Provides enterprise-grade observability for all LLM interactions:
- Token usage tracking per tenant/user
- Tool call tracing (which skills the agent invoked)
- Cost attribution (know which school costs the most API credits)
- Latency monitoring for LLM responses
- Hallucination tracking via score metadata

## Design Principles
1. **Graceful Degradation**: If Langfuse is unavailable or misconfigured, tracing fails silently
2. **Zero Impact on Core Flow**: LLM calls continue even if Langfuse servers are down
3. **Tenant-Aware**: All traces include tenant_id and user_id for cost attribution
4. **Structured Metadata**: Tool calls, token counts, and agent names are captured

## Usage
    from src.core.tracing import trace_llm_call
    
    async with trace_llm_call(
        tenant_id="uuid",
        user_id="uuid",
        user_prompt="Show attendance trends",
        agent_name="SupervisorAgent",
    ) as trace_ctx:
        # ... LLM call ...
        trace_ctx.record_response(
            text=response.text,
            tool_calls=response.tool_calls,
            token_usage=response.usage_metadata,
        )
"""

import logging
from contextlib import asynccontextmanager
from typing import Any, Optional
from uuid import UUID

logger = logging.getLogger(__name__)


class LangfuseTracer:
    """
    Langfuse tracing wrapper with graceful degradation.

    If Langfuse is not configured or unavailable, all tracing operations
    become no-ops — the core LLM flow continues uninterrupted.
    """

    def __init__(self):
        self._langfuse = None
        self._initialized = False

    def initialize(self, public_key: str, secret_key: str, host: str) -> bool:
        """
        Initialize Langfuse client.

        Args:
            public_key: Langfuse public key
            secret_key: Langfuse secret key
            host: Langfuse host URL

        Returns:
            True if initialized successfully, False otherwise
        """
        if self._initialized:
            return True

        try:
            from langfuse import Langfuse

            self._langfuse = Langfuse(
                public_key=public_key,
                secret_key=secret_key,
                host=host,
            )

            # Test connection (non-blocking)
            self._langfuse.auth_check()
            self._initialized = True
            logger.info("✅ Langfuse tracing initialized")
            return True

        except Exception as e:
            logger.warning(f"⚠️  Langfuse initialization failed (tracing disabled): {e}")
            self._langfuse = None
            self._initialized = False
            return False

    def is_available(self) -> bool:
        """Check if Langfuse tracing is active."""
        return self._initialized and self._langfuse is not None

    def create_trace(
        self,
        name: str,
        tenant_id: str,
        user_id: str,
        user_prompt: str,
        agent_name: str,
        metadata: Optional[dict[str, Any]] = None,
    ) -> Optional[Any]:
        """
        Create a Langfuse trace for an LLM interaction.

        Args:
            name: Trace name (e.g., "SupervisorAgent.chat")
            tenant_id: School UUID for cost attribution
            user_id: User UUID for cost attribution
            user_prompt: Original user message
            agent_name: Which agent handled the request
            metadata: Additional metadata (locale, role, etc.)

        Returns:
            Langfuse Trace object, or None if tracing unavailable
        """
        if not self.is_available():
            return None

        try:
            trace = self._langfuse.trace(
                name=name,
                user_id=user_id,
                metadata={
                    "tenant_id": tenant_id,
                    "agent": agent_name,
                    **(metadata or {}),
                },
            )

            # Record user prompt as input
            trace.update(input=user_prompt)

            return trace

        except Exception as e:
            logger.warning(f"Failed to create trace: {e}")
            return None

    def record_generation(
        self,
        trace: Any,
        model: str,
        user_prompt: str,
        response_text: str,
        tool_calls: list[dict[str, Any]],
        token_usage: dict[str, int],
        agent_name: str,
    ) -> None:
        """
        Record a generation event with full metadata.

        Args:
            trace: Langfuse Trace object
            model: LLM model name (e.g., "gemini-2.5-flash")
            user_prompt: Original user message
            response_text: LLM response text
            tool_calls: List of tool calls made by the agent
            token_usage: Token counts (prompt, completion, total)
            agent_name: Which agent handled the request
        """
        if not self.is_available() or trace is None:
            return

        try:
            # Create a span for the generation
            generation = trace.generation(
                name=f"{agent_name}.generation",
                model=model,
                input=user_prompt,
                output=response_text,
                metadata={
                    "tool_calls": [tc["name"] for tc in tool_calls] if tool_calls else [],
                    "agent": agent_name,
                },
                usage={
                    "input": token_usage.get("prompt_tokens", 0),
                    "output": token_usage.get("completion_tokens", 0),
                    "total": token_usage.get("total_tokens", 0),
                },
            )

            # Record tool calls as separate events if present
            if tool_calls:
                for tool_call in tool_calls:
                    trace.span(
                        name=f"tool_call.{tool_call['name']}",
                        input=tool_call.get("arguments", {}),
                        metadata={"agent": agent_name},
                    )

        except Exception as e:
            logger.warning(f"Failed to record generation: {e}")

    def shutdown(self) -> None:
        """Gracefully shut down Langfuse client."""
        if self._langfuse:
            try:
                self._langfuse.flush()
                logger.info("Langfuse traces flushed")
            except Exception as e:
                logger.warning(f"Failed to flush Langfuse traces: {e}")


# Global tracer singleton
_tracer = LangfuseTracer()


def get_tracer() -> LangfuseTracer:
    """Get the global Langfuse tracer instance."""
    return _tracer


def initialize_tracing(public_key: Optional[str], secret_key: Optional[str], host: Optional[str]) -> bool:
    """
    Initialize global tracing with graceful degradation.

    Returns True if tracing is available, False otherwise.
    """
    if not public_key or not secret_key or not host:
        logger.info("📊 Langfuse tracing not configured (missing credentials)")
        return False

    return _tracer.initialize(public_key, secret_key, host)


@asynccontextmanager
async def trace_llm_call(
    tenant_id: str,
    user_id: str,
    user_prompt: str,
    agent_name: str,
    model: str = "unknown",
    metadata: Optional[dict[str, Any]] = None,
):
    """
    Context manager for tracing LLM calls with automatic error handling.

    Usage:
        async with trace_llm_call(
            tenant_id=tenant_id,
            user_id=user_id,
            user_prompt="Show attendance trends",
            agent_name="SupervisorAgent",
            model="gemini-2.5-flash",
        ) as ctx:
            response = await llm_client.chat(...)
            ctx.record_response(
                text=response.text,
                tool_calls=response.tool_calls,
                token_usage=response.usage_metadata,
            )

    Yields:
        TraceContext object for recording responses
    """
    tracer = get_tracer()
    trace = None
    ctx = TraceContext()

    if tracer.is_available():
        trace = tracer.create_trace(
            name=f"{agent_name}.chat",
            tenant_id=tenant_id,
            user_id=user_id,
            user_prompt=user_prompt,
            agent_name=agent_name,
            metadata=metadata,
        )

    try:
        yield ctx
    except Exception as e:
        logger.error(f"Error during traced LLM call: {e}")
        if trace:
            trace.update(metadata={"error": str(e)})
        raise
    finally:
        # Record the response if available
        if trace and ctx.recorded:
            tracer.record_generation(
                trace=trace,
                model=model,
                user_prompt=user_prompt,
                response_text=ctx.text or "",
                tool_calls=ctx.tool_calls or [],
                token_usage=ctx.token_usage or {},
                agent_name=agent_name,
            )


class TraceContext:
    """Holds response data for recording traces."""

    def __init__(self):
        self.text: Optional[str] = None
        self.tool_calls: Optional[list[dict[str, Any]]] = None
        self.token_usage: Optional[dict[str, int]] = None
        self.recorded = False

    def record_response(
        self,
        text: str,
        tool_calls: Optional[list[dict[str, Any]]] = None,
        token_usage: Optional[dict[str, int]] = None,
    ) -> None:
        """Record the LLM response for tracing."""
        self.text = text
        self.tool_calls = tool_calls or []
        self.token_usage = token_usage or {}
        self.recorded = True
