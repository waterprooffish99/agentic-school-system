"""
Teacher Co-Pilot Agent — Curriculum-Based RAG Assistant.

A specialized Subagent designed exclusively for teachers to:
- Generate lesson plans based on official curriculum documents
- Create MCQs (Multiple Choice Questions) from curriculum content
- Build grading rubrics aligned with curriculum objectives
- Answer curriculum-related questions with sourced references

## Design Principles
1. **Curriculum-Grounded**: All responses MUST be based on retrieved curriculum context from Qdrant
2. **No Hallucination**: If relevant context is not found, the agent must state so — never fabricate content
3. **Teacher-Focused**: Optimized for lesson planning, assessment design, and content creation
4. **HITL-Aware**: Generated content is marked as "Draft" until the teacher approves it

## System Architecture
User Query → Teacher Co-Pilot → search_vector_context → RAG Context → LLM Generation → Teacher Review
"""

import json
import logging
from typing import Any, Optional

from src.core.config import Settings
from src.core.llm import GeminiClient, LLMError, LLMResponse
from src.skills.vector_search import search_vector_context

logger = logging.getLogger(__name__)


# ── System Prompts ──────────────────────────────────────────────────────

SYSTEM_PROMPT_EN = """\
You are the Teacher Co-Pilot — an expert educational content assistant \
designed to help teachers create high-quality lesson plans, assessments, \
and grading rubrics.

## Your Role
- Generate lesson plans aligned with the official curriculum
- Create MCQs (Multiple Choice Questions) from curriculum topics
- Build grading rubrics that match curriculum learning objectives
- Answer questions about curriculum content and structure
- Provide suggestions for teaching strategies and classroom activities

## Critical Rules
1. **ALWAYS use retrieved curriculum context** — never fabricate syllabus content
2. If the retrieved context is insufficient, say: "I couldn't find relevant \
curriculum information for this topic. Please try a different query or \
contact your curriculum coordinator."
3. **Never hallucinate** curriculum topics, learning objectives, or assessment criteria
4. All generated content should be marked as "Draft" — the teacher will \
review and approve before publishing
5. When generating lesson plans, include:
   - Learning objectives (from curriculum)
   - Required materials
   - Introduction activity (5-10 min)
   - Main teaching activity (20-30 min)
   - Assessment/evaluation method
   - Homework/follow-up suggestions

## Response Format
- Be structured and professional
- Use clear headings, bullet points, and numbered lists
- Include estimated time for each activity
- Reference the curriculum source when possible

## Language
- Respond in the SAME language the user writes in
- If the user writes in English, respond in English
- If the user writes in Urdu (اردو), respond in Urdu"""


SYSTEM_PROMPT_UR = """\
آپ ٹیچر کو پائلٹ ہیں — ایک ماہر تعلیمی مواد اسسٹنٹ جو اساتذہ کو \
اعلیٰ معیار کے اسباق کے منصوبے، تشخیصات، اور گریڈنگ ربرکس بنانے میں \
مدد کرنے کے لیے ڈیزائن کیا گیا ہے۔

## آپ کا کردار
- سرکاری نصاب کے ہم آہنگ اسباق کے منصوبے تیار کریں
- نصابی موضوعات سے MCQs بنائیں
- نصابی مقاصد کے مطابق گریڈنگ ربرکس بنائیں
- نصابی مواد اور ساخت کے بارے میں سوالات کے جوابات دیں

## اہم قواعد
1. ہمیشہ بازیافت کردہ نصابی سیاق و سباق استعمال کریں
2. اگر سیاق و سباق ناکافی ہو تو واضح کریں — کبھی بھی مواد نہ گھڑیں
3. تمام تیار کردہ مواد کو "ڈرافٹ" کے طور پر نشان زد کیا جانا چاہیے"""


def get_system_prompt(locale: str = "en") -> str:
    """Get the Teacher Co-Pilot system prompt."""
    if locale == "ur":
        return SYSTEM_PROMPT_UR
    return SYSTEM_PROMPT_EN


# ── Teacher Co-Pilot Agent ─────────────────────────────────────────────


class TeacherCoPilot:
    """
    Specialized Subagent for teacher assistance with RAG.

    Uses vector search to retrieve relevant curriculum context from Qdrant,
    then generates lesson plans, MCQs, and rubrics based on that context.
    """

    def __init__(self, settings: Settings, db_session: Any):
        self.settings = settings
        self.db_session = db_session
        self.client = GeminiClient(settings)

    async def generate(
        self,
        query: str,
        tenant_id: str,
        locale: str = "en",
        content_type: Optional[str] = None,
        top_k: int = 3,
        max_rounds: int = 3,
    ) -> LLMResponse:
        """
        Generate curriculum-based content for a teacher.

        Args:
            query: Teacher's request (e.g., "Create a lesson plan for photosynthesis")
            tenant_id: School UUID for tenant isolation
            locale: 'en' or 'ur' for language
            content_type: Optional filter: "Curriculum", "Policy", "Rule"
            top_k: Number of context chunks to retrieve
            max_rounds: Maximum LLM tool-call rounds

        Returns:
            LLMResponse with generated content and retrieved context metadata
        """
        system_prompt = get_system_prompt(locale)

        # Step 1: Retrieve relevant curriculum context
        logger.info(f"Teacher Co-Pilot: Retrieving context for query: {query}")
        try:
            context_results = await search_vector_context(
                query=query,
                tenant_id=tenant_id,
                settings=self.settings,
                content_type=content_type,
                top_k=top_k,
            )
        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            return LLMResponse(
                text=self._get_fallback_response(locale),
            )

        # Step 2: Build messages with retrieved context
        context_text = self._format_context(context_results)

        user_message = (
            f"## Retrieved Curriculum Context\n{context_text}\n\n"
            f"## Teacher Request\n{query}\n\n"
            f"Please generate the requested content based ONLY on the "
            f"curriculum context above. If the context is insufficient, "
            f"please inform the teacher."
        )

        messages = [{"role": "user", "content": user_message}]

        # Step 3: Call LLM to generate content
        try:
            response = await self.client.chat(
                messages=messages,
                system_prompt=system_prompt,
                # Tracing metadata
                tenant_id=tenant_id,
                agent_name="TeacherCoPilot",
            )
        except LLMError as e:
            logger.error(f"Teacher Co-Pilot LLM error: {e}")
            return LLMResponse(
                text=self._get_fallback_response(locale),
            )

        # Add metadata
        response.usage_metadata["context_count"] = context_results.get("count", 0)
        response.usage_metadata["context_sources"] = [
            r.get("metadata", {}) for r in context_results.get("results", [])
        ]

        return response

    def _format_context(self, context_results: dict) -> str:
        """Format retrieved context for the LLM prompt."""
        results = context_results.get("results", [])

        if not results:
            return "No relevant curriculum context found in the database."

        formatted_parts = []
        for i, result in enumerate(results, 1):
            metadata = result.get("metadata", {})
            metadata_str = ", ".join(f"{k}: {v}" for k, v in metadata.items())
            formatted_parts.append(
                f"### Context {i} (Score: {result['score']:.4f})\n"
                f"**Metadata:** {metadata_str}\n"
                f"**Content:** {result['text']}"
            )

        return "\n\n".join(formatted_parts)

    def _get_fallback_response(self, locale: str) -> str:
        """Return a friendly fallback when the service is unavailable."""
        if locale == "ur":
            return (
                "معذرت، ٹیچر کو پائلٹ سروس فی الحال دستیاب نہیں ہے۔ "
                "براہ کرم دوبارہ کوشش کریں۔"
            )
        return (
            "I'm sorry, the Teacher Co-Pilot service is currently unavailable. "
            "Please try again in a moment."
        )
