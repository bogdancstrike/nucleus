"""Loading a tag, the record it is applied to, and serialising both."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import NotFoundError
from src.core.utils.pagination import parse_uuid
from src.core.data.repository import get_or_404


def _load(session, tag_id: Any):
    from src.models.content import Tag

    tag = get_or_404(
        session,
        Tag,
        parse_uuid(tag_id, field="tag_id"),
        "That tag does not exist.",
        details={"id": str(tag_id)},
    )
    return tag


def _record(session, resource, identifier):
    from src.services.records.detail import _lookup

    row = session.scalars(_lookup(resource, identifier)).first()
    if row is None:
        raise NotFoundError(
            f"That {resource.label.rstrip('s').lower()} does not exist.",
            details={"resource_type": resource.key, "id": str(identifier)},
        )
    return row


def _state(tag) -> dict[str, Any]:
    return {
        "name": tag.name,
        "slug": tag.slug,
        "color": tag.color,
        "category": tag.category,
        "description": tag.description or "",
    }


def _serialize(tag) -> dict[str, Any]:
    return {
        "id": str(tag.id),
        "name": tag.name,
        "slug": tag.slug,
        "color": tag.color,
        "description": tag.description or "",
        "category": tag.category,
        "usage_count": int(tag.usage_count or 0),
        # A system tag may be recoloured and described but not renamed or
        # removed; the page needs to know which before it offers the control.
        "is_system": bool(tag.is_system),
    }
