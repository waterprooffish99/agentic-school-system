"""
Knowledge Ingestor — Populate Qdrant with Curriculum Data.

This standalone script initializes a Qdrant collection with dummy
curriculum documents for testing the RAG (Retrieval-Augmented Generation)
pipeline used by the Teacher Co-Pilot and Content Generator agents.

## Usage
    cd backend
    uv run python -m scripts.ingest_knowledge

## Environment Variables Required
    QDRANT_HOST: Qdrant server host (default: localhost)
    QDRANT_PORT: Qdrant server port (default: 6333)
    QDRANT_COLLECTION: Collection name (default: school_curriculum)
    GEMINI_API_KEY: For generating embeddings (optional — uses fallback)

## Documents Injected
1. Class 10 Biology Syllabus
2. Class 10 Mathematics Curriculum
3. School Disciplinary Policy
4. Fee Structure & Payment Guidelines
"""

import asyncio
import json
import os
import sys
from typing import Optional
from uuid import uuid4

# Add backend to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


# ── Dummy Curriculum Documents ────────────────────────────────────────

CURRICULUM_DOCS = [
    {
        "id": str(uuid4()),
        "content_type": "Curriculum",
        "text": (
            "Class 10 Biology Syllabus: "
            "This course covers fundamental concepts in biology including cell structure and function, "
            "human body systems (digestive, respiratory, circulatory, nervous), genetics and heredity, "
            "evolution and natural selection, ecology and ecosystems, biodiversity, and environmental science. "
            "Students will learn about the classification of living organisms (taxonomy), photosynthesis and "
            "cellular respiration, DNA replication and protein synthesis, and the impact of human activities "
            "on the environment. Laboratory work includes microscopy, dissection, and field studies. "
            "Assessment: 40% theory exams, 30% practical lab work, 20% projects, 10% class participation."
        ),
        "metadata": {
            "class_name": "10",
            "subject": "Biology",
            "academic_year": "2025-2026",
            "source": "National Curriculum Framework",
        },
    },
    {
        "id": str(uuid4()),
        "content_type": "Curriculum",
        "text": (
            "Class 10 Mathematics Curriculum: "
            "This curriculum encompasses algebra (linear equations, quadratic equations, polynomials, "
            "sequences and series), geometry (triangles, circles, coordinate geometry, trigonometry), "
            "statistics and probability (mean, median, mode, standard deviation, probability distributions), "
            "and number theory (real numbers, Euclid's division lemma, fundamental theorem of arithmetic). "
            "Students will develop problem-solving skills, logical reasoning, and mathematical proof techniques. "
            "Emphasis is placed on real-world applications including financial mathematics (simple and compound "
            "interest, annuities) and data analysis. Assessment: 50% written exams, 30% problem-solving assignments, "
            "20% group projects and presentations."
        ),
        "metadata": {
            "class_name": "10",
            "subject": "Mathematics",
            "academic_year": "2025-2026",
            "source": "National Curriculum Framework",
        },
    },
    {
        "id": str(uuid4()),
        "content_type": "Policy",
        "text": (
            "School Disciplinary Policy: "
            "All students are expected to maintain a high standard of behavior and respect within the school "
            "environment. The disciplinary framework follows a three-tier approach: (1) Minor infractions "
            "(tardiness, dress code violations, classroom disruptions) result in verbal warnings and parent "
            "notification. (2) Moderate infractions (bullying, academic dishonesty, repeated minor violations) "
            "result in written warnings, detention, and mandatory parent-teacher meetings. (3) Major infractions "
            "(physical violence, theft, substance abuse, severe harassment) result in suspension hearings and "
            "potential expulsion. All disciplinary actions must be documented in the student's disciplinary record "
            "and reviewed by the Principal before finalization. Students have the right to appeal disciplinary "
            "decisions through the school grievance committee. The policy emphasizes restorative justice principles "
            "and aims to educate rather than punish. Parents will be notified within 24 hours of any disciplinary action."
        ),
        "metadata": {
            "category": "Student Conduct",
            "effective_date": "2025-01-01",
            "last_reviewed": "2025-06-15",
            "approved_by": "School Board",
        },
    },
    {
        "id": str(uuid4()),
        "content_type": "Policy",
        "text": (
            "Fee Structure & Payment Guidelines: "
            "The academic year fee structure for 2025-2026 is as follows: Tuition fees vary by grade level — "
            "Classes 1-5: PKR 15,000/month, Classes 6-8: PKR 20,000/month, Classes 9-10: PKR 25,000/month. "
            "Additional charges include: Laboratory fee (PKR 2,000/year), Library fee (PKR 1,000/year), "
            "Sports fee (PKR 1,500/year), and Technology fee (PKR 3,000/year). Payment is due by the 10th of "
            "each month. Late payments incur a penalty of PKR 500 per week. Families facing financial hardship may "
            "apply for fee waivers or installment plans through the school administration office. Fee waivers are "
            "reviewed quarterly and require documentation of financial need. Scholarship students (top 5% academic "
            "performers) receive a 50% tuition discount. All fees are non-refundable once the academic term has "
            "begun. Fee challans are generated automatically and distributed via the school management system."
        ),
        "metadata": {
            "category": "Financial",
            "effective_date": "2025-01-01",
            "last_reviewed": "2025-07-01",
            "approved_by": "Finance Committee",
        },
    },
]


# ── Embedding Generation ──────────────────────────────────────────────


async def generate_embedding(text: str, gemini_api_key: Optional[str]) -> list[float]:
    """Generate embedding for a text chunk."""
    if not gemini_api_key:
        print("⚠️  GEMINI_API_KEY not set — using random embedding fallback")
        import random
        random.seed(42)  # Deterministic for testing
        return [random.uniform(-0.1, 0.1) for _ in range(768)]

    from google import genai

    client = genai.Client(api_key=gemini_api_key)
    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text,
    )

    if result.embeddings:
        return list(result.embeddings[0].values)

    raise ValueError("No embedding returned from Gemini")


# ── Main Ingestion Logic ──────────────────────────────────────────────


async def ingest_documents():
    """Ingest curriculum documents into Qdrant."""
    from qdrant_client import AsyncQdrantClient, models
    from qdrant_client.models import Distance, PointStruct, VectorParams

    qdrant_host = os.getenv("QDRANT_HOST", "qdrant")
    qdrant_port = int(os.getenv("QDRANT_PORT", "6333"))
    qdrant_api_key = os.getenv("QDRANT_API_KEY", "")
    collection_name = os.getenv("QDRANT_COLLECTION", "school_curriculum")
    gemini_api_key = os.getenv("GEMINI_API_KEY")
    tenant_id = os.getenv("TENANT_ID", "00000000-0000-0000-0000-000000000001")

    print(f"🔌 Connecting to Qdrant at {qdrant_host}:{qdrant_port}...")
    client = AsyncQdrantClient(
        url=f"http://{qdrant_host}:{qdrant_port}",
        api_key=qdrant_api_key if qdrant_api_key else None,
    )

    # Create collection if it doesn't exist
    collections = await client.get_collections()
    collection_names = [c.name for c in collections.collections]

    if collection_name in collection_names:
        print(f"🗑️  Deleting existing collection: {collection_name}")
        await client.delete_collection(collection_name)

    print(f"📦 Creating collection: {collection_name}")
    await client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(size=3072, distance=Distance.COSINE),
    )

    # Generate embeddings and upload documents
    print(f"📝 Ingesting {len(CURRICULUM_DOCS)} documents...")
    points = []

    for doc in CURRICULUM_DOCS:
        print(f"  • Generating embedding: {doc['metadata'].get('subject', doc['metadata'].get('category', 'Unknown'))}")
        embedding = await generate_embedding(doc["text"], gemini_api_key)

        payload = {
            "id": doc["id"],
            "tenant_id": tenant_id,
            "content_type": doc["content_type"],
            "text": doc["text"],
            **doc["metadata"],
        }

        points.append(
            PointStruct(
                id=doc["id"],
                vector=embedding,
                payload=payload,
            )
        )

    # Upload batch
    print(f"🚀 Uploading {len(points)} points to Qdrant...")
    client.upload_points(collection_name=collection_name, points=points)

    # Verify
    count = await client.count(collection_name=collection_name)
    print(f"✅ Successfully ingested {count.count} documents into '{collection_name}'")

    # Test search
    print("\n🔍 Testing vector search...")
    test_query = "What topics are covered in Class 10 Biology?"
    test_embedding = await generate_embedding(test_query, gemini_api_key)

    results = await client.search(
        collection_name=collection_name,
        query_vector=test_embedding,
        limit=2,
        with_payload=True,
    )

    print(f"\n📊 Search results for: '{test_query}'")
    for i, hit in enumerate(results, 1):
        payload = hit.payload
        print(f"  {i}. [{payload.get('content_type')}] Score: {hit.score:.4f}")
        print(f"     {payload.get('text', '')[:120]}...")

    await client.close()
    print("\n✨ Knowledge ingestion complete!")


def main():
    """Entry point."""
    print("=" * 60)
    print("ASMS Knowledge Ingestor — Populating Qdrant Vector DB")
    print("=" * 60)
    print()

    try:
        asyncio.run(ingest_documents())
    except Exception as e:
        print(f"\n❌ Ingestion failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
