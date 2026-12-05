"""Creating a group."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core import audit
from src.core.http.errors import ConflictError
from src.services.people.groups.checks import (
    MEMBERS_PERMISSION,
    VIEW_PERMISSION,
    _checked_kind,
    _checked_name,
    _slug,
)
from src.services.people.groups.group_catalogue import summarise
from src.core.utils.cleaners import string_of


def create(session, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Make a group. It grants nothing until somebody with `roles.manage` says so.

    Two permissions would be needed to create a group *with* grants, so a
    creation never carries them: whoever may add people makes the group, and
    whoever may grant permissions fills them in. That keeps the create form one
    privilege level rather than an unpredictable two.
    """
    principal.require(VIEW_PERMISSION, MEMBERS_PERMISSION)
    from src.models.identity import Group

    name = _checked_name(payload.get("name"))
    kind = _checked_kind(payload.get("kind"))
    slug = _slug(name)

    clash = session.scalar(
        select(Group).where(Group.slug == slug, Group.deleted_at.is_(None))
    )
    if clash is not None:
        raise ConflictError(
            f"A group called {clash.name!r} already uses the handle {slug!r}.",
            details={"slug": slug, "existing": str(clash.id)},
        )

    row = Group(
        name=name,
        slug=slug,
        kind=kind,
        description=string_of(payload.get("description"), field="description").strip() or None,
        color=string_of(payload.get("color"), field="color") or "#0891b2",
        # Never on creation, whatever the payload says — see the docstring.
        permissions=[],
    )
    session.add(row)
    session.flush()

    audit.record(
        session,
        action="CREATE",
        resource_type="group",
        resource_id=row.id,
        resource_label=row.name,
        principal=principal,
        after={"name": row.name, "kind": row.kind, "slug": row.slug},
        message=f"created the group {row.name}",
    )
    return summarise(row)
