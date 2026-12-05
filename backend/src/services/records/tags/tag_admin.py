"""The tag vocabulary: list, create, change."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core import audit
from src.core.http.errors import ConflictError, ValidationError
from src.services.records.explorer import resources
from src.services.records.tags.checks import (
    CATEGORIES,
    MAX_PER_RECORD,
    _category,
    _colour,
    _description,
    _name,
    _object,
    slugify,
)
from src.services.records.tags.tag_records import _serialize, _state

#: Managing the vocabulary. Applying a tag is `records.update` — see above.
MANAGE_PERMISSION = "tags.manage"


APPLY_PERMISSION = "records.update"


def vocabulary(session, *, principal) -> dict[str, Any]:
    """Every tag, with how often it is used and who may change it."""
    from src.models.content import Tag

    rows = session.scalars(
        select(Tag).order_by(Tag.usage_count.desc(), Tag.name.asc())
    ).all()
    return {
        "items": [_serialize(tag) for tag in rows],
        "total": len(rows),
        "categories": [
            {"value": name, "count": sum(1 for tag in rows if tag.category == name)}
            for name in CATEGORIES
        ],
        # So the page can disable a control with a reason rather than hide one
        # and leave somebody wondering whether the feature exists (§76).
        "can_manage": principal.can(MANAGE_PERMISSION),
        "limit_per_record": MAX_PER_RECORD,
        "taggable": sorted(resources()),
    }


def create(session, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Add a tag to the vocabulary."""
    from src.models.content import Tag

    principal.require(MANAGE_PERMISSION)
    body = _object(payload)
    name = _name(body.get("name"))
    slug = slugify(name)
    if not slug:
        raise ValidationError("A tag needs a name.", details={"field": "name"})

    existing = session.scalars(select(Tag).where(Tag.slug == slug)).first()
    if existing is not None:
        # Named, so the answer is "it is already there" rather than "no".
        raise ConflictError(
            f"“{existing.name}” already exists.",
            details={"slug": slug, "id": str(existing.id)},
        )

    tag = Tag(
        name=name,
        slug=slug,
        color=_colour(body.get("color")),
        description=_description(body.get("description")),
        category=_category(body.get("category")),
        created_by_id=principal.user_id,
        usage_count=0,
        is_system=False,
    )
    session.add(tag)
    session.flush()

    audit.record(
        session,
        action="CREATE",
        resource_type="tag",
        resource_id=tag.id,
        resource_label=tag.name,
        principal=principal,
        after=_state(tag),
        message=f"created the tag {tag.name}",
    )
    session.flush()
    return _serialize(tag)
