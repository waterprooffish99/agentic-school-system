"""
`generate_document` Skill — PDF Document Generation (Mock).

This endpoint generates digitally signed PDFs for:
- Fee challans (payment receipts)
- Report cards (academic performance)
- Certificates (attendance, conduct, etc.)

## Current Status: MOCK

The actual PDF generation logic (WeasyPrint / ReportLab / wkhtmltopdf)
is mocked for now. The API contract and OpenAPI documentation are fully
implemented so the AI Supervisor can plan and call this Skill correctly.

## Implementation Plan (TODO)

When the real PDF engine is integrated:
1. Use WeasyPrint for HTML→PDF conversion (Python-native, no external deps)
2. Store templates in `/backend/src/templates/pdf/` as Jinja2 HTML
3. Sign PDFs with school's digital certificate
4. Upload to S3-compatible storage and return presigned URL
5. Cache generated documents in Redis with TTL

---

## Skills Mapping (for Agent Supervisor)

| Endpoint                                | Skill Name              | Used By              |
|-----------------------------------------|-------------------------|----------------------|
| POST /v1/skills/generate_document       | `generate_document`     | Triage, Grader       |

## Example Agent Usage

Agent prompt: "Generate fee challan for Ahmed - Class 10, April 2026"
→ Agent calls: POST /v1/skills/generate_document
   { "template_id": "fee-challan", "data": {"student_name": "Ahmed", "class": "Class 10", "amount": 5000, "month": "April 2026"}, "locale": "en" }
→ Returns: { "pdf_url": "https://storage.asms.com/docs/uuid.pdf", "expires_at": "2026-04-11T00:00:00Z" }
"""

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from src.api.middleware.rbac import TEACHER_OR_ABOVE
from src.api.v1.schemas import ErrorResponse
from src.core.auth import TokenPayload, get_current_user

router = APIRouter(prefix="/v1/skills", tags=["Agent Skills"])


# ── Templates Registry ────────────────────────────────────────────

TEMPLATE_REGISTRY = {
    "fee-challan": {
        "description": "Monthly fee payment challan with school header, student details, amount, and due date",
        "required_fields": ["student_name", "class_name", "amount", "due_date", "month"],
        "locale_support": True,
    },
    "report-card": {
        "description": "Academic report card with grades, attendance summary, and teacher remarks",
        "required_fields": ["student_name", "class_name", "academic_year", "grades", "attendance_rate", "teacher_remark"],
        "locale_support": True,
    },
    "attendance-certificate": {
        "description": "Certificate of attendance for a given period",
        "required_fields": ["student_name", "class_name", "from_date", "to_date", "attendance_percentage"],
        "locale_support": True,
    },
    "disciplinary-notice": {
        "description": "Formal disciplinary notice with incident details",
        "required_fields": ["student_name", "class_name", "incident_date", "incident_description", "action_taken"],
        "locale_support": True,
    },
}


# ── Schemas ───────────────────────────────────────────────────────


class GenerateDocumentRequest(BaseModel):
    """
    Request to generate a PDF document from a template.

    The template determines the document type and required data fields.
    Currently mocked — returns a placeholder URL without generating a real PDF.
    """

    template_id: str = Field(
        ...,
        description=(
            "Document template identifier. Available templates: "
            f"{', '.join(TEMPLATE_REGISTRY.keys())}"
        ),
        examples=["fee-challan", "report-card", "attendance-certificate"],
    )
    data: dict[str, Any] = Field(
        ...,
        description=(
            "Template data fields. Required fields vary by template — "
            "see the template registry for each template's required_fields."
        ),
        examples=[
            {
                "student_name": "Ahmed Khan",
                "class_name": "Class 10",
                "amount": 5000,
                "due_date": "2026-04-15",
                "month": "April 2026",
            }
        ],
    )
    locale: str = Field(
        default="en",
        pattern="^(en|ur)$",
        description="Document language: 'en' for English, 'ur' for Urdu (affects RTL layout)",
    )
    student_id: Optional[str] = Field(
        default=None,
        description="UUID of the student this document relates to (for audit trail)",
    )


class GenerateDocumentResponse(BaseModel):
    """
    Response from successful document generation.

    Returns a presigned URL to download the generated PDF.
    The URL expires after 7 days for security.
    """

    pdf_url: str = Field(
        ...,
        description="Presigned download URL for the generated PDF",
    )
    document_id: str = Field(
        ...,
        description="Unique identifier for this document generation request",
    )
    template_id: str = Field(..., description="Template used")
    expires_at: str = Field(
        ...,
        description="ISO 8601 timestamp when the download URL expires",
    )
    status: str = Field(
        default="generated",
        description="Document status: 'generated' (mock) or 'pending' (async)",
    )


# ── Endpoint ──────────────────────────────────────────────────────


@router.post(
    "/generate_document",
    response_model=GenerateDocumentResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid template or missing required fields"},
        403: {"model": ErrorResponse, "description": "Insufficient privileges"},
        500: {"model": ErrorResponse, "description": "Document generation failed"},
    },
    summary="Generate a PDF document from template (Agent Skill: generate_document)",
    description=(
        "Generate a digitally signed PDF document from a predefined template.\n\n"
        "Supported document types:\n"
        "- **fee-challan**: Monthly fee payment receipt\n"
        "- **report-card**: Academic performance report\n"
        "- **attendance-certificate**: Proof of attendance for a period\n"
        "- **disciplinary-notice**: Formal incident notice\n\n"
        "**Agent Skill**: `generate_document` — Call when the Triage Subagent "
        "needs to produce a document for a parent (e.g., fee challan via WhatsApp), "
        "or when the Grading Subagent needs to generate a report card after "
        "semester-end grading.\n\n"
        "**Locale Support**: Urdu documents use RTL layout with appropriate "
        "font rendering. The locale parameter controls this.\n\n"
        "**Example**: 'Send Ahmed's fee challan to his parent' → "
        "Agent calls generate_document with template='fee-challan' → "
        "Agent calls trigger_notification with the returned PDF URL"
    ),
    dependencies=[Depends(TEACHER_OR_ABOVE)],
)
async def generate_document(
    body: GenerateDocumentRequest,
    current_user: TokenPayload = Depends(get_current_user),
):
    """
    Generate a PDF document from template (MOCK implementation).

    Validates the template exists and required fields are present,
    then returns a placeholder URL. The real PDF generation will be
    implemented with WeasyPrint + Jinja2 templates.
    """
    # Validate template exists
    template = TEMPLATE_REGISTRY.get(body.template_id)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown template '{body.template_id}'. "
            f"Available: {', '.join(TEMPLATE_REGISTRY.keys())}",
        )

    # Validate required fields
    missing = [f for f in template["required_fields"] if f not in body.data]
    if missing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Missing required fields for template '{body.template_id}': {', '.join(missing)}",
        )

    # ── MOCK: Real implementation would:                          ──
    #   1. Render Jinja2 HTML template with body.data               ──
    #   2. Convert HTML → PDF via WeasyPrint                        ──
    #   3. Sign PDF with digital certificate                        ──
    #   4. Upload to S3 storage                                     ──
    #   5. Return presigned download URL                            ──

    document_id = str(uuid.uuid4())
    expires_at = datetime.now(UTC) + timedelta(days=7)

    return GenerateDocumentResponse(
        pdf_url=f"https://storage.asms.com/docs/{document_id}.pdf",
        document_id=document_id,
        template_id=body.template_id,
        expires_at=expires_at.isoformat(),
        status="generated",
    )
