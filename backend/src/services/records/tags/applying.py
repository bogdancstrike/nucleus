"""Applying tags to records in bulk, creating new tags on the way where allowed."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core import audit
from src.core.http.errors import ValidationError
from src.core.utils.pagination import parse_uuid
from src.services.records.explorer import resource_for
from src.services.records.tags.checks import _wanted
from src.services.records.tags.tag_records import _record
from src.services.records.tags.derived import _recount, _resync
from src.services.records.tags.tag_admin import APPLY_PERMISSION
from src.services.records.tags.tagging import on_record


def apply(
    session, resource_type: Any, resource_id: Any, payload: Any, *, principal
) -> dict[str, Any]:
    """Set the tags on one record — the whole set, in one call.

    Never add-one and remove-one. Two people editing the same record's tags
    with those would interleave into a set neither of them chose, and each
    would see their own change land and the other's vanish.

    Tags may be named that do not exist yet; they are *not* created here. A
    typo would otherwise become a permanent member of a shared vocabulary,
    which is exactly what having a vocabulary is meant to prevent.
    """
    from src.models.content import Tag, TagLink

    resource = resource_for(resource_type, principal=principal)
    principal.require(APPLY_PERMISSION)
    identifier = parse_uuid(resource_id, field="resource_id")
    row = _record(session, resource, identifier)

    wanted = _wanted(payload)
    known = (
        {tag.slug: tag for tag in session.scalars(select(Tag).where(Tag.slug.in_(wanted))).all()}
        if wanted
        else {}
    )
    unknown = [slug for slug in wanted if slug not in known]
    if unknown:
        raise ValidationError(
            "Those tags do not exist. Add them to the vocabulary first.",
            details={"unknown": unknown, "field": "tags"},
        )

    links = session.scalars(
        select(TagLink).where(
            TagLink.resource_type == resource.key,
            TagLink.resource_id == str(identifier),
        )
    ).all()
    was = sorted(link.tag.name for link in links if link.tag is not None)

    # Every tag whose count this gesture could move: the ones losing a link and
    # the ones gaining one. Collected before the deletes, because a deleted
    # link cannot be asked what it pointed at.
    touched = {link.tag for link in links if link.tag is not None}
    touched.update(known.values())

    keep = {known[slug].id for slug in wanted}
    held = {link.tag_id for link in links}
    for link in links:
        if link.tag_id not in keep:
            session.delete(link)
    for slug in wanted:
        tag = known[slug]
        if tag.id not in held:
            session.add(
                TagLink(
                    tag_id=tag.id,
                    resource_type=resource.key,
                    resource_id=str(identifier),
                    assigned_by_id=principal.user_id,
                )
            )
    session.flush()

    names = _resync(session, resource.key, str(identifier))
    for tag in touched:
        _recount(session, tag)
    session.flush()

    if was != names:
        # Audited as a change to the *record*, because that is what it is: the
        # record's classification moved, and it belongs on that record's own
        # history beside every other edit (§21).
        audit.record(
            session,
            action="UPDATE",
            resource_type=resource.key,
            resource_id=identifier,
            resource_label=resource.label_for(row),
            principal=principal,
            before={"tags": was},
            after={"tags": names},
            message=f"retagged {resource.label_for(row)}",
        )
        session.flush()

    return on_record(session, resource.key, identifier, principal=principal)
