"""Editing a tag: name, colour, category and description."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core import audit
from src.core.http.errors import ConflictError, ValidationError
from src.services.records.tags.checks import (
    _category,
    _colour,
    _description,
    _name,
    _object,
    slugify,
)
from src.services.records.tags.tag_records import _load, _serialize, _state
from src.services.records.tags.derived import _resync_everything_tagged
from src.services.records.tags.tag_admin import MANAGE_PERMISSION


def update(session, tag_id: Any, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Rename, recolour or recategorise a tag.

    A rename rewrites the derived array on every record carrying it, which is
    the reason the links are the truth: without them a rename would be a
    thousand string replacements nobody could undo.
    """
    from src.models.content import Tag

    principal.require(MANAGE_PERMISSION)
    tag = _load(session, tag_id)
    body = _object(payload)
    before = _state(tag)

    if "name" in body:
        name = _name(body["name"])
        if tag.is_system and slugify(name) != tag.slug:
            # Its name is quoted by automations, saved searches and reports;
            # renaming it would silently change what those match.
            raise ValidationError(
                f"“{tag.name}” is a system tag and cannot be renamed. "
                "Its colour and description can be changed.",
                details={"id": str(tag.id), "is_system": True},
            )
        slug = slugify(name)
        clash = session.scalars(
            select(Tag).where(Tag.slug == slug, Tag.id != tag.id)
        ).first()
        if clash is not None:
            raise ConflictError(
                f"“{clash.name}” already uses that name.", details={"slug": slug}
            )
        tag.name = name
        tag.slug = slug
    if "color" in body:
        tag.color = _colour(body["color"])
    if "description" in body:
        tag.description = _description(body["description"])
    if "category" in body:
        tag.category = _category(body["category"])

    session.flush()
    after = _state(tag)
    if before != after:
        audit.record(
            session,
            action="UPDATE",
            resource_type="tag",
            resource_id=tag.id,
            resource_label=tag.name,
            principal=principal,
            before=before,
            after=after,
            message=f"changed the tag {tag.name}",
        )
        if before["name"] != after["name"]:
            _resync_everything_tagged(session, tag)
        session.flush()
    return _serialize(tag)
