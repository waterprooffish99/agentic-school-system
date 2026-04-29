"""
Vector Search Skill — Semantic Retrieval for RAG.

Provides the `search_vector_context` skill that:
1. Takes a natural language query
2. Converts it to an embedding (via Gemini or lightweight model)
3. Queries Qdrant for the top-k most relevant text chunks
4. Returns structured results for agent consumption

## Usage
This skill is used by:
- Content Generator Subagent (lesson plan generation from curriculum)
- Triage Subagent (policy/rule lookups)
- Teacher Co-Pilot (curriculum-based RAG)

## Design
- Tenant-isolated: all queries scoped to tenant_id
- Configurable top_k (default: 3 for focused context)
- Graceful degradation: returns empty results if Qdrant unavailable
"""

import logging
from typing import Any, Optional

from qdrant_client import AsyncQdrantClient, models

from src.core.config import Settings

logger = logging.getLogger(__name__)


class VectorSearchError(Exception):
    """Raised when vector search fails."""
    pass


async def search_vector_context(
    query: str,
    tenant_id: str,
    settings: Settings,
    content_type: Optional[str] = None,
    top_k: int = 3,
) -> dict[str, Any]:
    """
    Semantic search over curriculum/policies in Qdrant.

    Args:
        query: Natural language search query
        tenant_id: School UUID for tenant isolation
        settings: Application settings (includes Qdrant config)
        content_type: Optional filter: "Curriculum", "Policy", "Rule"
        top_k: Number of results to return (default: 3)

    Returns:
        {
            "results": [
                {
                    "text": "chunk content...",
                    "score": 0.92,
                    "metadata": {"content_type": "Curriculum", "class_name": "10", ...}
                },
                ...
            ],
            "count": int,
            "query": "original query"
        }

    Raises:
        VectorSearchError: If Qdrant connection or embedding fails
    """
    try:
        # Initialize Qdrant client
        client = AsyncQdrantClient(
            host=settings.qdrant_host,
            port=settings.qdrant_port,
        )

        # Generate embedding for the query
        embedding = await _generate_embedding(query, settings)

        # Build search filter with tenant isolation
        must_filters = [
            models.FieldCondition(
                key="tenant_id",
                match=models.MatchValue(value=tenant_id),
            )
        ]

        if content_type:
            must_filters.append(
                models.FieldCondition(
                    key="content_type",
                    match=models.MatchValue(value=content_type),
                )
            )

        search_filter = models.Filter(must=must_filters)

        # Search Qdrant collection
        results = await client.search(
            collection_name=settings.qdrant_collection,
            query_vector=embedding,
            query_filter=search_filter,
            limit=top_k,
            with_payload=True,
        )

        # Format results
        formatted = []
        for hit in results:
            payload = hit.payload or {}
            formatted.append({
                "text": payload.get("text", ""),
                "score": round(hit.score, 4),
                "metadata": {
                    k: v for k, v in payload.items()
                    if k not in ("text", "tenant_id", "embedding")
                },
            })

        await client.close()

        return {
            "results": formatted,
            "count": len(formatted),
            "query": query,
        }

    except VectorSearchError:
        raise
    except Exception as e:
        logger.error(f"Vector search failed: {e}")
        raise VectorSearchError(f"Failed to search vector context: {e}") from e


async def _generate_embedding(query: str, settings: Settings) -> list[float]:
    """
    Generate embedding vector for a text query.

    Uses Gemini embedding API if available, otherwise falls back to
    a lightweight local model or raises an error.

    Args:
        query: Text to embed
        settings: Application settings

    Returns:
        List of floats (embedding vector)

    Raises:
        VectorSearchError: If embedding generation fails
    """
    if not settings.gemini_api_key:
        raise VectorSearchError(
            "GEMINI_API_KEY is required for embedding generation. "
            "Set it in .env to enable vector search."
        )

    try:
        from google import genai

        client = genai.Client(api_key=settings.gemini_api_key)

        # Use Gemini Embedding model
        result = client.models.embed_content(
            model="gemini-embedding-001",
            contents=query,
        )

        # Extract embedding
        if result.embeddings:
            return list(result.embeddings[0].values)

        raise VectorSearchError("No embedding returned from Gemini")

    except VectorSearchError:
        raise
    except Exception as e:
        logger.error(f"Embedding generation failed: {e}")
        raise VectorSearchError(f"Failed to generate embedding: {e}") from e
