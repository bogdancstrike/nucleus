"""Removing a tag, and the tags on one record."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core import audit
from src.core.http.errors import ValidationError
from src.core.utils.pagination import parse_uuid
from src.services.records.explorer import resource_for
from src.services.records.tags.checks import MAX_PER_RECORD
from src.services.records.tags.tag_records import _load, _serialize
from src.services.records.tags.derived import _resync
from src.services.records.tags.tag_admin import (
    APPLY_PERMISSION,
    MANAGE_PERMISSION,
)


def remove(session, tag_id: Any, *, principal) -> dict[str, Any]:
    """Delete a tag and take it off everything it was on."""
    from src.models.content import TagLink

    principal.require(MANAGE_PERMISSION)
    tag = _load(session, tag_id)
    if tag.is_system:
        raise ValidationError(
            f"“{tag.name}” is a system tag and cannot be removed. "
            "Automations and saved searches quote it by name.",
            details={"id": str(tag.id), "is_system": True},
        )

    links = session.scalars(select(TagLink).where(TagLink.tag_id == tag.id)).all()
    touched = [(link.resource_type, link.resource_id) for link in links]
    label = tag.name

    for link in links:
        session.delete(link)
    session.delete(tag)
    session.flush()

    # The array on each record is a cache of the links, so it has to be
    # rewritten wherever one went — otherwise a deleted tag stays on the lists
    # forever, which is the failure mode of a denormalised column with no
    # single writer.
    for resource_type, resource_id in touched:
        _resync(session, resource_type, resource_id)

    audit.record(
        session,
        action="DELETE",
        resource_type="tag",
        resource_id=tag_id,
        resource_label=label,
        principal=principal,
        before={"name": label},
        after={"deleted": True},
        message=f"removed the tag {label} from {len(touched)} records",
        metadata={"records": len(touched)},
    )
    session.flush()
    return {"id": str(tag_id), "deleted": True, "name": label, "records": len(touched)}


def on_record(session, resource_type: Any, resource_id: Any, *, principal) -> dict[str, Any]:
    """The tags a record carries, and whether this reader may change them."""
    from src.models.content import Tag, TagLink

    resource = resource_for(resource_type, principal=principal)
    identifier = str(parse_uuid(resource_id, field="resource_id"))

    rows = session.scalars(
        select(Tag)
        .join(TagLink, TagLink.tag_id == Tag.id)
        .where(TagLink.resource_type == resource.key, TagLink.resource_id == identifier)
        .order_by(Tag.name.asc())
    ).all()
    return {
        "resource_type": resource.key,
        "resource_id": identifier,
        "items": [_serialize(tag) for tag in rows],
        "can_apply": principal.can(APPLY_PERMISSION),
        "limit": MAX_PER_RECORD,
    }
