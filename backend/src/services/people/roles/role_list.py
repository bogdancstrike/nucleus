"""Role limits, the catalogue, the list, and changing a role."""

from __future__ import annotations

import re
from typing import Any

from sqlalchemy import func, select

from src.core.auth import ALL_PERMISSIONS, PERMISSION_GROUPS
from src.services.people.roles.serializers import _serialize

VIEW_PERMISSION = "roles.manage"


MANAGE_PERMISSION = "roles.manage"


#: A role code is a stable identifier: `permissions_for` looks a role up by
#: it, `REALM_ROLE_MAP` maps Keycloak's names onto it, and an audit row quotes
#: it years later. Letters, digits and underscores only, and never renamed.
_CODE = re.compile(r"[A-Z0-9_]{2,48}")


def catalogue() -> dict[str, Any]:
    """Every permission the code checks for, grouped as the matrix renders it."""
    return {
        "groups": [
            {
                "name": group,
                "permissions": [{"code": code, "label": label} for code, label in entries],
            }
            for group, entries in PERMISSION_GROUPS.items()
        ],
        "total": len(ALL_PERMISSIONS),
    }


def listing(session, *, principal) -> dict[str, Any]:
    """The roles in force, with what each grants and how many people hold it."""
    principal.require(VIEW_PERMISSION)
    from src.models.identity import Role, User

    counts = dict(
        session.execute(
            select(User.role_id, func.count())
            .where(User.deleted_at.is_(None))
            .group_by(User.role_id)
        ).all()
    )
    rows = session.scalars(select(Role).order_by(Role.rank.desc())).all()

    return {
        "items": [_serialize(row, counts.get(row.id, 0), principal) for row in rows],
        "total": len(rows),
        "permissions": catalogue(),
        "your_role": principal.role_code,
    }
