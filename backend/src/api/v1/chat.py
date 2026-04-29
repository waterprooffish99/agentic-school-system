"""
Chat API — AI Supervisor Endpoint.

POST /v1/chat — Send a message to the ASMS Academic Mentor (Supervisor Agent).

This endpoint connects the Next.js Chat UI to the backend Supervisor Agent,
enabling real LLM-powered conversations with access to school database tools.

## Request
{
    "messages": [{"role": "user", "content": "..."}],
    "locale": "en" | "ur",
}

## Response
{
    "text": "Natural language response from the AI Mentor",
    "usage": {"prompt_tokens": 123, "completion_tokens": 45, "total_tokens": 168}
}

## Auth
Requires valid JWT Bearer token. tenant_id and role are extracted from claims.
"""

from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from src.agents.supervisor import SupervisorAgent
from src.core.auth import TokenPayload, get_current_user
from src.core.config import Settings, get_settings
from src.database.session import get_db

router = APIRouter(prefix="/v1", tags=["AI Chat"])


# ── Schemas ─────────────────────────────────────────────────────────────


class ChatMessage(BaseModel):
    role: str = Field(
        ...,
        pattern="^(user|assistant)$",
        description="Message role: 'user' or 'assistant' (for conversation history)",
    )
    content: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        description="Message text content",
    )


class ChatRequest(BaseModel):
    """
    Chat request to the AI Supervisor Agent.

    The messages array contains the conversation history so far.
    The latest message should have role='user'.
    """

    messages: list[ChatMessage] = Field(
        ...,
        min_length=1,
        max_length=20,
        description="Conversation history (max 20 messages)",
    )
    locale: str = Field(
        default="en",
        pattern="^(en|ur)$",
        description="Response language: 'en' for English, 'ur' for Urdu",
    )


class ChatUsage(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class ChatResponse(BaseModel):
    """
    Response from the AI Academic Mentor.
    """

    text: str = Field(..., description="Natural language response from the AI Mentor")
    usage: Optional[ChatUsage] = Field(default=None, description="Token usage metadata")


# ── Endpoint ────────────────────────────────────────────────────────────


@router.post(
    "/chat",
    response_model=ChatResponse,
    responses={
        503: {"description": "AI service unavailable (no API key configured)"},
    },
    summary="Chat with the AI Academic Mentor (Supervisor Agent)",
    description=(
        "Send a message to the ASMS Academic Mentor — the AI Supervisor Agent.\n\n"
        "The agent has access to school database tools and can answer questions "
        "about attendance, students, fees, and more using real data.\n\n"
        "**Conversation History**: Include previous messages in the `messages` "
        "array for multi-turn conversations. The latest message should have "
        "`role: 'user'`.\n\n"
        "**Bilingual**: Set `locale` to 'ur' for Urdu responses. The agent "
        "will respond in the same language as the user's input.\n\n"
        "**Tools**: The agent can query the database for attendance, student "
        "lists, and queue financial transactions (pending human approval)."
    ),
)
async def chat(
    body: ChatRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
):
    """
    Chat with the AI Academic Mentor.

    Routes the conversation through the Supervisor Agent, which may
    call database tools before returning a response.
    """
    if not settings.has_llm:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI service is not configured. Set GEMINI_API_KEY in .env.",
        )

    # Convert Pydantic models to dicts
    messages = [m.model_dump() for m in body.messages]

    # Create Supervisor Agent
    agent = SupervisorAgent(settings, db)

    # Process conversation
    response = await agent.chat(
        messages=messages,
        tenant_id=str(current_user.tenant_id),
        user_role=current_user.role.value if hasattr(current_user.role, "value") else str(current_user.role),
        locale=body.locale,
    )

    usage = None
    if response.usage_metadata:
        usage = ChatUsage(
            prompt_tokens=response.usage_metadata.get("prompt_tokens", 0),
            completion_tokens=response.usage_metadata.get("completion_tokens", 0),
            total_tokens=response.usage_metadata.get("total_tokens", 0),
        )

    return ChatResponse(text=response.text, usage=usage)
