"""Withdrawing a request, and finding the one pending for a subject."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import select

from src.core.utils.clock import now
from src.core.http.errors import NotFoundError, ValidationError
from src.models.decisions.approvals import ApprovalRequest
from src.services.decisions.approvals.listing_view import _load, entry
from src.services.decisions.approvals.registry import _event, provider_for


def withdraw(session, ident: Any, *, principal) -> dict[str, Any]:
    row = _load(session, ident)
    if str(row.requester_id) != str(principal.user_id):
        raise NotFoundError("That request does not exist.")
    if row.status != "PENDING":
        raise ValidationError(f"{row.reference} was already {row.status.lower()}.")
    provider = provider_for(row.kind)
    if provider.extra.get("on_withdraw"):
        provider.extra["on_withdraw"](session, row)
    row.status = "WITHDRAWN"
    row.decided_at = now()
    row.history = [*(row.history or []),
                   _event("WITHDRAWN", actor_id=principal.user_id, actor_label=principal.full_name)]
    session.flush()
    return entry(session, row.id, principal=principal)


def find_pending(session, *, kind: str, subject_type: str, subject_id: Any) -> ApprovalRequest | None:
    return session.scalars(
        select(ApprovalRequest).where(
            ApprovalRequest.kind == kind,
            ApprovalRequest.subject_type == subject_type,
            ApprovalRequest.subject_id == str(subject_id),
            ApprovalRequest.status == "PENDING",
        )
    ).first()


def as_uuid(value: Any) -> UUID | None:
    try:
        return UUID(str(value))
    except (TypeError, ValueError):
        return None
