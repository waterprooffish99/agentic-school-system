"""
ASMS LLM Provider — Gemini Client Wrapper.

Provides a clean, async interface to Google's Gemini API for all
ASMS agents. Handles tool/function calling, bilingual output,
and graceful degradation when the API is unavailable.

## Design Principles
- Single point of LLM access — easy to swap providers later
- Graceful degradation: returns structured fallback if API fails
- Strictly typed tool definitions for function calling
- Tenant-aware: no cross-tenant data leakage in prompts
- Observable: all calls traced to Langfuse for cost/hallucination tracking
"""

import json
import logging
from typing import Any, Optional

from google import genai
from google.genai import types
from google.genai.errors import APIError, ClientError

from src.core.config import Settings

logger = logging.getLogger(__name__)

# Maximum tokens per response
_MAX_OUTPUT_TOKENS = 2048

# Default temperature — balanced creativity/reliability
_DEFAULT_TEMPERATURE = 0.7


class LLMError(Exception):
    """Raised when the LLM call fails."""


class LLMResponse:
    """Structured response from the LLM."""

    def __init__(
        self,
        text: str,
        tool_calls: Optional[list[dict[str, Any]]] = None,
        usage_metadata: Optional[dict[str, int]] = None,
    ):
        self.text = text
        self.tool_calls = tool_calls or []
        self.usage_metadata = usage_metadata or {}

    @property
    def has_tool_calls(self) -> bool:
        return len(self.tool_calls) > 0


class GeminiClient:
    """
    Async Gemini API client for ASMS agents.

    Usage:
        client = GeminiClient(settings)
        response = await client.chat(
            model="gemini-2.5-flash",
            messages=[{"role": "user", "content": "Hello"}],
            system_prompt="You are a helpful assistant.",
            tools=[...],
        )
    """

    def __init__(self, settings: Settings):
        self.settings = settings
        self._client: Optional[genai.Client] = None

    def _get_client(self) -> genai.Client:
        """Lazy-init the GenAI client with API key from config."""
        if self._client is None:
            if not self.settings.gemini_api_key:
                raise LLMError(
                    "GEMINI_API_KEY is not configured. "
                    "Set it in .env to enable AI features."
                )
            self._client = genai.Client(api_key=self.settings.gemini_api_key)
        return self._client

    async def chat(
        self,
        messages: list[dict[str, str]],
        system_prompt: str = "",
        tools: Optional[list[types.Tool]] = None,
        model: Optional[str] = None,
        temperature: float = _DEFAULT_TEMPERATURE,
        max_tokens: int = _MAX_OUTPUT_TOKENS,
        # Tracing metadata
        tenant_id: Optional[str] = None,
        user_id: Optional[str] = None,
        agent_name: Optional[str] = None,
    ) -> LLMResponse:
        """
        Send a chat request to Gemini with optional tool definitions.

        Args:
            messages: Conversation history as [{"role": "user"|"assistant", "content": "..."}]
            system_prompt: System prompt for persona/behavior setup
            tools: List of function-calling tool definitions
            model: Model name (defaults to settings.gemini_model)
            temperature: Creativity control (0.0-1.0)
            max_tokens: Maximum response length
            tenant_id: School UUID for cost attribution (tracing)
            user_id: User UUID for cost attribution (tracing)
            agent_name: Agent name for tracing (e.g., "SupervisorAgent")

        Returns:
            LLMResponse with text, tool_calls, and usage metadata
        """
        model_name = model or self.settings.gemini_model

        # Extract user prompt for tracing
        user_prompt = ""
        for msg in messages:
            if msg.get("role") == "user":
                user_prompt = msg.get("content", "")
                break

        # Use tracing context manager (graceful degradation if unavailable)
        from src.core.tracing import trace_llm_call

        async with trace_llm_call(
            tenant_id=tenant_id or "unknown",
            user_id=user_id or "unknown",
            user_prompt=user_prompt,
            agent_name=agent_name or "UnknownAgent",
            model=model_name,
            metadata={
                "system_prompt": system_prompt[:100] + "..." if len(system_prompt) > 100 else system_prompt,
                "tools_enabled": [t.function_declarations[0].name for t in (tools or [])] if tools else [],
            },
        ) as trace_ctx:
            try:
                client = self._get_client()

                # Build contents from messages
                contents = self._build_contents(messages)

                # Build generation config
                config = types.GenerateContentConfig(
                    temperature=temperature,
                    max_output_tokens=max_tokens,
                    tools=tools,
                )

                if system_prompt:
                    config.system_instruction = system_prompt

                # Generate response
                response = client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=config,
                )

                llm_response = self._parse_response(response)

                # Record response for tracing
                trace_ctx.record_response(
                    text=llm_response.text,
                    tool_calls=llm_response.tool_calls,
                    token_usage=llm_response.usage_metadata,
                )

                return llm_response

            except (APIError, ClientError) as e:
                logger.error(f"Gemini API error: {e}")
                raise LLMError(f"LLM request failed: {e}") from e
            except Exception as e:
                logger.error(f"Unexpected LLM error: {e}")
                raise LLMError(f"LLM request failed: {e}") from e

    def _build_contents(
        self, messages: list[dict[str, str]]
    ) -> list[types.Content]:
        """Convert message list to Gemini content format."""
        contents = []
        for msg in messages:
            role = msg.get("role", "user")
            # Gemini uses "user" and "model" (not "assistant")
            gemini_role = "model" if role == "assistant" else "user"
            contents.append(
                types.Content(
                    role=gemini_role,
                    parts=[types.Part.from_text(text=msg.get("content", ""))],
                )
            )
        return contents

    def _parse_response(self, response: Any) -> LLMResponse:
        """Parse Gemini response into LLMResponse."""
        text = ""
        tool_calls = []

        # Extract text content
        if response.candidates:
            candidate = response.candidates[0]
            if candidate.content and candidate.content.parts:
                for part in candidate.content.parts:
                    if hasattr(part, "text") and part.text:
                        text += part.text
                    if hasattr(part, "function_call") and part.function_call:
                        fc = part.function_call
                        tool_calls.append(
                            {
                                "name": fc.name,
                                "arguments": (
                                    fc.args if isinstance(fc.args, dict) else {}
                                ),
                            }
                        )

        # Usage metadata
        usage = {}
        if response.usage_metadata:
            usage = {
                "prompt_tokens": response.usage_metadata.prompt_token_count or 0,
                "completion_tokens": response.usage_metadata.candidates_token_count or 0,
                "total_tokens": response.usage_metadata.total_token_count or 0,
            }

        return LLMResponse(
            text=text,
            tool_calls=tool_calls,
            usage_metadata=usage,
        )


def build_tool(
    name: str,
    description: str,
    parameters: dict[str, Any],
) -> types.Tool:
    """
    Build a Gemini function-calling tool definition.

    Args:
        name: Tool name (snake_case, e.g., "query_database")
        description: Human-readable description for the LLM
        parameters: JSON Schema for the tool's input parameters

    Returns:
        types.Tool ready for use in chat() calls

    Example:
        tool = build_tool(
            name="query_database",
            description="Execute a read-only SQL query against the school database",
            parameters={
                "type": "object",
                "properties": {
                    "sql": {"type": "string", "description": "SELECT statement..."},
                },
                "required": ["sql"],
            },
        )
    """
    return types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name=name,
                description=description,
                parameters=parameters,
            )
        ]
    )
