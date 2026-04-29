"""
Finance & HITL API — Fee Transactions, Payments, and Approval Workflow.

This module implements the financial ledger endpoints with mandatory
Human-in-the-Loop (HITL) approval gates.

## HITL Contract

All financial writes follow a two-phase commit:

    Phase 1: POST /v1/finance/transactions
        → Creates record with status="QueuedForApproval"

    Phase 2: PATCH /v1/finance/transactions/{id}/approve
        → Principal/Accountant approves → status="Approved", executes

    Phase 3: PATCH /v1/finance/transactions/{id}/execute
        → System marks as Completed (automated after approval)

No financial record can reach "Completed" without passing through
the approval gate first. This is enforced at the API level (RBAC)
and the data model level (status transitions).

---

## Skills Mapping (for Agent Supervisor)

| Endpoint                                    | Skill Name              | Used By              |
|---------------------------------------------|-------------------------|----------------------|
| POST /v1/finance/transactions               | `create_transaction`    | Triage, Data Analyst |
| GET /v1/finance/transactions                | `list_transactions`     | Data Analyst         |
| PATCH /v1/finance/transactions/{id}/approve | `approve_transaction`   | Principal/Accountant |
| PATCH /v1/finance/transactions/{id}/reject  | `reject_transaction`    | Principal/Accountant |
| DELETE /v1/finance/transactions/{id}        | `cancel_transaction`    | Creator (queued only)|
"""

from datetime import UTC, datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.middleware.rbac import ACCOUNTANT_OR_ABOVE, PRINCIPAL_OR_ABOVE
from src.api.v1.schemas import (
    ErrorResponse,
    TransactionApproveResponse,
    TransactionCreate,
    TransactionRead,
    TransactionStatus,
)
from src.core.auth import TokenPayload, get_current_user
from src.database.session import get_db
from src.models import Transaction as TransactionModel

router = APIRouter(prefix="/v1/finance", tags=["Finance & HITL"])


# ── POST /v1/finance/transactions ─────────────────────────────────


@router.post(
    "/transactions",
    response_model=TransactionRead,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid transaction data"},
        403: {"model": ErrorResponse, "description": "Insufficient privileges"},
    },
    summary="Queue a financial transaction for HITL approval",
    description=(
        "Create a new financial transaction record and queue it for human approval.\n\n"
        "**This endpoint does NOT finalize any financial action.** It creates a record "
        "with `status='QueuedForApproval'` and `approval_status='PendingApproval'`. "
        "The transaction will only be executed after a Principal or Accountant "
        "explicitly approves it via `PATCH /v1/finance/transactions/{id}/approve`.\n\n"
        "**Agent Skill**: `create_transaction` — Call when a user (Teacher, Parent, "
        "or Agent) initiates a financial action such as recording a fee payment, "
        "scheduling a salary, or logging an expense. The agent should inform the user "
        "that the transaction is pending approval.\n\n"
        "**HITL Guarantee**: No money changes hands until the approval endpoint is hit "
        "by an authorized role (Principal or Accountant).\n\n"
        "**Example**: 'Record fee payment of 5000 PKR for student Ahmed' → "
        "`POST /v1/finance/transactions {amount: 5000, type: FeeCollection, user_id: ...}`"
    ),
)
async def create_transaction(
    body: TransactionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user),
):
    """
    Queue a financial transaction for HITL approval.

    Returns the created record with status='QueuedForApproval'.
    """
    record = TransactionModel(
        tenant_id=current_user.tenant_id,
        user_id=body.user_id,
        amount=body.amount,
        type=body.type.value,
        status=TransactionStatus.QUEUED_FOR_APPROVAL.value,
        approval_status="PendingApproval",
        reason=body.reason,
    )
    db.add(record)
    await db.flush()
    await db.refresh(record)

    return record


# ── GET /v1/finance/transactions ──────────────────────────────────


@router.get(
    "/transactions",
    response_model=list[TransactionRead],
    responses={
        403: {"model": ErrorResponse, "description": "Insufficient privileges"},
    },
    summary="List financial transactions (filtered by tenant and status)",
    description=(
        "Retrieve financial transactions for the authenticated user's tenant.\n\n"
        "Supports filtering by `status`, `approval_status`, `type`, and `user_id`.\n\n"
        "**Agent Skill**: `list_transactions` — Call when the Principal or Accountant "
        "needs to review pending approvals, audit financial history, or generate "
        "fee reports.\n\n"
        "**Example queries for Agent**: "
        "'Show all pending fee approvals' → "
        "`GET /v1/finance/transactions?approval_status=PendingApproval`\n"
        "'List all salary payments this month' → "
        "`GET /v1/finance/transactions?type=SalaryPayment`"
    ),
    dependencies=[Depends(PRINCIPAL_OR_ABOVE)],
)
async def list_transactions(
    approval_status: Optional[str] = Query(
        default=None,
        description="Filter by approval status: Approved, Rejected, PendingApproval",
    ),
    txn_type: Optional[str] = Query(
        default=None,
        alias="type",
        description="Filter by type: FeeCollection, SalaryPayment, Expense",
    ),
    user_id: Optional[str] = Query(
        default=None,
        description="Filter by user UUID",
    ),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user),
):
    """List financial transactions with optional filters."""
    query = select(TransactionModel).where(
        TransactionModel.tenant_id == current_user.tenant_id
    )

    if approval_status:
        query = query.where(TransactionModel.approval_status == approval_status)
    if txn_type:
        query = query.where(TransactionModel.type == txn_type)
    if user_id:
        query = query.where(TransactionModel.user_id == user_id)

    query = (
        query.order_by(TransactionModel.created_at.desc())
        .limit(limit)
        .offset(offset)
    )

    result = await db.execute(query)
    return list(result.scalars().all())


# ── PATCH /v1/finance/transactions/{id}/approve ──────────────────


@router.patch(
    "/transactions/{transaction_id}/approve",
    response_model=TransactionApproveResponse,
    responses={
        403: {"model": ErrorResponse, "description": "Insufficient privileges"},
        404: {"model": ErrorResponse, "description": "Transaction not found"},
        409: {"model": ErrorResponse, "description": "Transaction cannot be approved"},
    },
    summary="Approve a pending financial transaction (HITL gate)",
    description=(
        "Approve a queued financial transaction. This is the **HITL approval gate**.\n\n"
        "Only Principal or Accountant roles can approve. Once approved:\n"
        "1. `approval_status` changes to 'Approved'\n"
        "2. `status` changes to 'Completed'\n"
        "3. `approved_by` is set to the approver's user ID\n"
        "4. `updated_at` records the approval timestamp\n\n"
        "**Agent Skill**: `approve_transaction` — This is a **human-only** action. "
        "AI agents should NEVER call this endpoint directly. The agent can only "
        "surface pending transactions for human review and remind the user to approve.\n\n"
        "**Constraint**: Only transactions with `approval_status='PendingApproval'` "
        "can be approved. Already approved or rejected transactions return 409 Conflict."
    ),
    dependencies=[Depends(ACCOUNTANT_OR_ABOVE)],
)
async def approve_transaction(
    transaction_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user),
):
    """
    Approve a pending financial transaction (HITL gate).

    Changes status from QueuedForApproval → Approved → Completed.
    """
    stmt = select(TransactionModel).where(
        and_(
            TransactionModel.id == transaction_id,
            TransactionModel.tenant_id == current_user.tenant_id,
        )
    )
    result = await db.execute(stmt)
    txn = result.scalar_one_or_none()

    if not txn:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found",
        )

    if txn.approval_status != "PendingApproval":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Transaction cannot be approved — current status: {txn.approval_status}",
        )

    txn.approval_status = "Approved"
    txn.status = "Completed"
    txn.approved_by = current_user.user_id

    await db.flush()

    return TransactionApproveResponse(
        status="Approved",
        executed_at=datetime.now(UTC),
    )


# ── PATCH /v1/finance/transactions/{id}/reject ───────────────────


@router.patch(
    "/transactions/{transaction_id}/reject",
    responses={
        403: {"model": ErrorResponse, "description": "Insufficient privileges"},
        404: {"model": ErrorResponse, "description": "Transaction not found"},
        409: {"model": ErrorResponse, "description": "Transaction cannot be rejected"},
    },
    summary="Reject a pending financial transaction (HITL gate)",
    description=(
        "Reject a queued financial transaction. The Principal or Accountant "
        "reviews the transaction and decides to reject it.\n\n"
        "Changes `approval_status` to 'Rejected' and `status` to 'Rejected'.\n\n"
        "**Agent Skill**: `reject_transaction` — **Human-only** action. "
        "The agent should not auto-reject; only present this as an option "
        "to the authorized user."
    ),
    dependencies=[Depends(ACCOUNTANT_OR_ABOVE)],
)
async def reject_transaction(
    transaction_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user),
):
    """Reject a pending financial transaction."""
    stmt = select(TransactionModel).where(
        and_(
            TransactionModel.id == transaction_id,
            TransactionModel.tenant_id == current_user.tenant_id,
        )
    )
    result = await db.execute(stmt)
    txn = result.scalar_one_or_none()

    if not txn:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found",
        )

    if txn.approval_status != "PendingApproval":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Transaction cannot be rejected — current status: {txn.approval_status}",
        )

    txn.approval_status = "Rejected"
    txn.status = "Rejected"

    await db.flush()

    return {"status": "Rejected", "rejected_at": datetime.now(UTC)}
