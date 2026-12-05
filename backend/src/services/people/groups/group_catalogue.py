"""The groups list declaration: columns, filters and the summary row."""

from __future__ import annotations

from typing import Any

from sqlalchemy import Select, func, select

from src.core import vocabulary
from src.core.auth import ALL_PERMISSIONS, PERMISSION_LABELS
from src.core.utils.clock import iso
from src.core.data.query import Field, FieldSet, count_of
from src.services.people.groups.checks import GRANTS_PERMISSION, MEMBERS_PERMISSION, VIEW_PERMISSION


def _fields() -> FieldSet:
    """Built lazily so importing this module does not pull the models at boot."""
    from src.models.identity import Group

    return FieldSet(
        Field("name", Group.name, searchable=True),
        Field("slug", Group.slug, searchable=True),
        Field("description", Group.description, searchable=True),
        Field("kind", Group.kind, kind="enum", facet=True, choices=vocabulary.GROUP_KIND),
        Field("permissions", Group.permissions, kind="array", label="Grants"),
        Field("created_at", Group.created_at, kind="datetime", label="Created"),
        Field("id", Group.id, kind="uuid", label="Group ID"),
    )


DEFAULT_COLUMNS = ("name", "kind", "permissions", "members")


def _statement() -> Select:
    from src.models.identity import Group

    return select(Group).where(Group.deleted_at.is_(None))


def summarise(row, *, members: int = 0) -> dict[str, Any]:
    """One group, as a table row."""
    return {
        "id": str(row.id),
        "name": row.name,
        "slug": row.slug,
        "description": row.description,
        "kind": row.kind,
        "color": row.color,
        "permissions": list(row.permissions or []),
        "member_count": members,
        "created_at": iso(row.created_at),
        "updated_at": iso(row.updated_at),
    }


def catalogue(session, *, principal) -> dict[str, Any]:
    """The vocabulary the group editor is built from.

    Ships the *permission catalogue* too, so the grants editor offers exactly
    what the code checks for — the same reason the role matrix reads it rather
    than listing permissions of its own.
    """
    principal.require(VIEW_PERMISSION)
    from src.models.identity import Group

    counted = dict(
        session.execute(
            select(Group.kind, func.count())
            .where(Group.deleted_at.is_(None))
            .group_by(Group.kind)
        ).all()
    )
    return {
        "fields": _fields().describe(),
        "default_columns": list(DEFAULT_COLUMNS),
        "kinds": [
            {"key": kind, "count": int(counted.get(kind, 0))}
            for kind in vocabulary.GROUP_KIND
        ],
        "permissions": [
            {"code": code, "label": PERMISSION_LABELS.get(code, code)}
            for code in ALL_PERMISSIONS
        ],
        "total": count_of(session, _statement()),
        # The two privileges this page needs, answered once rather than
        # guessed at per control.
        "can_manage_members": principal.can(MEMBERS_PERMISSION),
        "can_manage_grants": principal.can(GRANTS_PERMISSION),
    }
