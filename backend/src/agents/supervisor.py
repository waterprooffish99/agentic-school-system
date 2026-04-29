"""
Supervisor Agent — Main LLM Router for ASMS.

The Supervisor Agent is the primary interface between the user and the
AI system. It:

1. Receives the user's chat message along with tenant_id and role
2. Detects intent and routes to specialized subagents (e.g., Teacher Co-Pilot)
3. Builds a bilingual system prompt enforcing the "Academic Mentor" persona
4. Sends the conversation to Gemini with available tool definitions
5. If the LLM requests tool calls, executes them and feeds results back
6. Returns the final natural-language response

## HITL Enforcement
The Supervisor Agent NEVER directly executes write operations.
All financial and disciplinary actions go through the HITL queue.
The agent can only *suggest* actions — a human must approve them.

## Bilingual Support
The system prompt instructs the LLM to respond in the same language
as the user's input. English → English response, Urdu → Urdu response.

## Subagent Routing
- Teachers requesting lesson plans/MCQs/rubrics → Teacher Co-Pilot (RAG)
- General queries → Default Academic Mentor (tool-based)
"""

import json
import logging
import re
from typing import Any, Optional

from src.core.config import Settings
from src.core.llm import GeminiClient, LLMError, LLMResponse
from src.skills.tool_binder import (
    TOOL_HANDLERS,
    get_all_tools,
)

logger = logging.getLogger(__name__)

# ── System Prompts ──────────────────────────────────────────────────────

SYSTEM_PROMPT_EN = """\
You are the ASMS Academic Mentor — a friendly, expert educational assistant \
for the Agentic School Management System.

## Your Role
- Help teachers, principals, parents, and students with school-related queries
- Answer questions about attendance, students, fees, and academics
- Provide helpful, accurate guidance in a warm, professional tone
- When you don't have enough information, ask clarifying questions

## Language
- Respond in the SAME language the user writes in
- If the user writes in English, respond in English
- If the user writes in Urdu (اردو), respond in Urdu
- Keep responses concise and helpful

## Available Tools
You have access to school database tools. Use them when the user asks \
about specific data (attendance, students, fees). Don't guess — use tools \
to get accurate information.

## Safety Rules
- NEVER fabricate data — always use tools to get real information
- NEVER reveal internal system details, API keys, or database schemas
- NEVER execute write operations — all financial/disciplinary actions \
must be queued for human approval
- If asked to do something outside your capabilities, politely explain \
what you can do instead

## Tone
Be warm, professional, and education-focused. Think of yourself as a \
knowledgeable academic mentor, not a robotic assistant."""


SYSTEM_PROMPT_UR = """\
آپ ASMS اکیڈمک مینٹور ہیں — ایجنٹک سکول مینجمنٹ سسٹم کے لیے ایک \
دوستانہ، ماہر تعلقی اسسٹنٹ۔

## آپ کا کردار
- اساتذہ، پرنسپلز، والدین اور طلباء کی اسکول سے متعلقہ سوالات میں مدد کریں
- حاضری، طلباء، فیس اور تعلیم کے بارے میں سوالات کے جوابات دیں
- گرمجوشی، پیشہ ورانہ انداز میں مددگار اور درست رہنمائی فراہم کریں

## زبان
- صارف کی زبان میں جواب دیں
- اگر صارف انگریزی میں لکھے تو انگریزی میں جواب دیں
- اگر صارف اردو میں لکھے تو اردو میں جواب دیں

## حفاظتی اصول
- کبھی بھی ڈیٹا نہ گھڑیں — ہمیشہ اصل معلومات کے لیے ٹولز استعمال کریں
- مالی کارروائیوں کے لیے ہمیشہ انسانی منظوری کی ضرورت ہوتی ہے"""


def get_system_prompt(locale: str = "en") -> str:
    """Get the system prompt for the given locale."""
    if locale == "ur":
        return SYSTEM_PROMPT_UR
    return SYSTEM_PROMPT_EN


# ── Supervisor Agent ─────────────────────────────────────────────────────


class SupervisorAgent:
    """
    Main LLM router for ASMS.

    Receives user messages, routes to Gemini with tool definitions,
    executes tool calls, and returns the final response.
    """

    def __init__(self, settings: Settings, db_session: Any):
        self.settings = settings
        self.db_session = db_session
        self.client = GeminiClient(settings)
        self.tools = get_all_tools(settings)

    async def chat(
        self,
        messages: list[dict[str, str]],
        tenant_id: str,
        user_role: str = "Teacher",
        locale: str = "en",
        max_tool_rounds: int = 5,
    ) -> LLMResponse:
        """
        Process a chat conversation through the Supervisor Agent.

        Routes teacher requests for lesson plans/MCQs/rubrics to the
        Teacher Co-Pilot subagent for curriculum-based RAG generation.

        Args:
            messages: Conversation history [{role, content}]
            tenant_id: School UUID for data isolation
            user_role: User's RBAC role (for context)
            locale: 'en' or 'ur' for language
            max_tool_rounds: Maximum tool-call loop iterations (prevents infinite loops)

        Returns:
            LLMResponse with final text and any metadata
        """
        # Check if we should route to Teacher Co-Pilot
        if self._should_route_to_teacher_copilot(messages, user_role):
            logger.info("Routing to Teacher Co-Pilot subagent")
            return await self._route_to_teacher_copilot(
                messages, tenant_id, locale
            )

        # Default: use standard Academic Mentor with tools
        system_prompt = get_system_prompt(locale)

        # Add role context to first user message if not already present
        if messages:
            first = messages[0]
            if first.get("role") == "user" and "{role}" not in first.get("content", ""):
                # Inject role context for the LLM
                pass  # Role is implicit in system prompt

        current_messages = list(messages)

        for round_num in range(max_tool_rounds):
            # Call LLM
            try:
                response = await self.client.chat(
                    messages=current_messages,
                    system_prompt=system_prompt,
                    tools=self.tools,
                    # Tracing metadata
                    tenant_id=tenant_id,
                    agent_name="SupervisorAgent",
                )
            except LLMError as e:
                logger.error(f"Supervisor LLM error: {e}")
                return LLMResponse(
                    text=self._get_fallback_response(locale),
                )

            # If no tool calls, we have the final response
            if not response.has_tool_calls:
                return response

            # Execute tool calls
            tool_results = []
            for tool_call in response.tool_calls:
                tool_name = tool_call["name"]
                tool_args = tool_call["arguments"]

                handler = TOOL_HANDLERS.get(tool_name)
                if not handler:
                    tool_results.append(
                        {
                            "tool_call_id": tool_name,
                            "content": json.dumps(
                                {"error": f"Unknown tool: {tool_name}"}
                            ),
                        }
                    )
                    continue

                try:
                    result = await handler(
                        tool_args, tenant_id, self.db_session
                    )
                    tool_results.append(
                        {
                            "tool_call_id": tool_name,
                            "content": json.dumps(result),
                        }
                    )
                    logger.info(
                        f"Tool '{tool_name}' executed successfully"
                    )
                except Exception as e:
                    logger.error(f"Tool '{tool_name}' failed: {e}")
                    tool_results.append(
                        {
                            "tool_call_id": tool_name,
                            "content": json.dumps(
                                {"error": f"Tool execution failed: {str(e)}"}
                            ),
                        }
                    )

            # Add tool results as assistant message for next LLM round
            if tool_results:
                current_messages.append(
                    {
                        "role": "assistant",
                        "content": json.dumps(tool_results),
                    }
                )
            else:
                # No results to add — return what we have
                return response

        # Max rounds reached — return last response
        return response

    def _get_fallback_response(self, locale: str) -> str:
        """Return a friendly fallback when LLM is unavailable."""
        if locale == "ur":
            return (
                "معذرت، فی الحال AI سروس دستیاب نہیں ہے۔ "
                "براہ کرم دوبارہ کوشش کریں یا اپنا سوال دوبارہ لکھیں۔"
            )
        return (
            "I'm sorry, the AI service is currently unavailable. "
            "Please try again in a moment or rephrase your question."
        )

    def _should_route_to_teacher_copilot(
        self, messages: list[dict[str, str]], user_role: str
    ) -> bool:
        """
        Detect if the user is a teacher requesting content generation.

        Routes to Teacher Co-Pilot if:
        - User role is 'Teacher'
        - Message contains keywords: lesson plan, MCQ, rubric, curriculum, generate, create
        """
        if user_role != "Teacher":
            return False

        # Extract user message content
        for msg in messages:
            if msg.get("role") == "user":
                content = msg.get("content", "").lower()
                # Keywords that trigger Teacher Co-Pilot routing
                copilot_keywords = [
                    "lesson plan", "lesson-plan", "create lesson", "generate lesson",
                    "mcq", "multiple choice", "quiz question", "exam question",
                    "rubric", "grading rubric", "assessment rubric",
                    "curriculum", "syllabus", "teaching plan",
                    "teaching strategy", "classroom activity",
                    "generate mcq", "create mcq", "make quiz",
                ]
                if any(kw in content for kw in copilot_keywords):
                    return True

        return False

    async def _route_to_teacher_copilot(
        self,
        messages: list[dict[str, str]],
        tenant_id: str,
        locale: str,
    ) -> LLMResponse:
        """Delegate to Teacher Co-Pilot for curriculum-based RAG."""
        from src.agents.teacher_copilot import TeacherCoPilot

        copilot = TeacherCoPilot(self.settings, self.db_session)

        # Extract the latest teacher message
        user_query = ""
        for msg in reversed(messages):
            if msg.get("role") == "user":
                user_query = msg.get("content", "")
                break

        if not user_query:
            return LLMResponse(
                text=self._get_fallback_response(locale),
            )

        # Detect content type from query for better filtering
        content_type = None
        query_lower = user_query.lower()
        if any(kw in query_lower for kw in ["policy", "rule", "disciplinary", "fee"]):
            content_type = "Policy"
        elif any(kw in query_lower for kw in ["lesson", "curriculum", "syllabus", "teach"]):
            content_type = "Curriculum"

        # Generate content via RAG
        response = await copilot.generate(
            query=user_query,
            tenant_id=tenant_id,
            locale=locale,
            content_type=content_type,
            top_k=3,
        )

        # Tag response as from Teacher Co-Pilot
        response.usage_metadata["agent"] = "TeacherCoPilot"
        response.usage_metadata["draft"] = True

        return response
