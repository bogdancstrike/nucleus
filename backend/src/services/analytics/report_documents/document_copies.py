"""Removing and duplicating a report document."""

from __future__ import annotations

from typing import Any

from src.core import audit
from src.core.utils.clock import now
from src.models.personal import ReportDocument
from src.services.analytics.report_documents.serializers import (
    _copy_name,
    _owned,
    _serialize,
    _slug,
    _state,
    _visible,
)
from src.services.analytics.report_documents.vocabulary import DEFAULT_PAGE, KIND, MANAGE_PERMISSION


def remove(session, document_id: Any, *, principal) -> dict[str, Any]:
    principal.require(MANAGE_PERMISSION)
    row = _owned(session, document_id, principal)
    before = _state(row)
    row.deleted_at = now()
    audit.record(
        session, action="DELETE", resource_type=KIND, resource_id=row.id,
        resource_label=row.name, principal=principal, before=before,
        message=f"deleted report document {row.name}", activity=False,
    )
    return {"id": str(row.id), "deleted": True, "name": row.name}


def duplicate(session, document_id: Any, *, principal) -> dict[str, Any]:
    """A private copy, owned by whoever asked — the template pattern.

    A document is the closest thing this platform has to a template: the
    quarterly review is the same six blocks with a different period every time.
    Copying is how that works, and the copy shares nothing, because inheriting
    the original's audience would publish an unfinished draft to its members.
    """
    principal.require(MANAGE_PERMISSION)
    source = _visible(session, document_id, principal)
    row = ReportDocument(
        owner_id=principal.user_id,
        organization_id=principal.organization_id,
        name=_copy_name(session, source.name, principal),
        slug=_slug(source.name),
        description=source.description,
        scope="PRIVATE",
        page=dict(source.page or DEFAULT_PAGE),
        blocks=[dict(block) for block in (source.blocks or [])],
    )
    session.add(row)
    session.flush()
    audit.record(
        session, action="CREATE", resource_type=KIND, resource_id=row.id,
        resource_label=row.name, principal=principal, after=_state(row),
        message=f"copied report document {source.name}", activity=False,
    )
    return _serialize(session, row, principal)
