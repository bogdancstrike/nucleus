"""Group fields, columns, and the checks names, kinds and grants pass."""

from __future__ import annotations

import re
from typing import Any

from src.core import vocabulary
from src.core.auth import ALL_PERMISSIONS
from src.core.http.errors import ValidationError

#: Reading who is in what. The same permission the user list needs, because a
#: group's membership is directory information.
VIEW_PERMISSION = "users.view"


#: Changing membership, and creating or removing a group.
MEMBERS_PERMISSION = "users.manage"


#: Changing what a group *grants*. Deliberately the permission that governs the
#: role matrix: editing a group's permissions is granting permissions, and
#: giving that away with `users.manage` would make `users.manage` mean
#: everything. See the module docstring.
GRANTS_PERMISSION = "roles.manage"


#: A group name has to fit a chip, a heading and a filter menu.
_NAME = re.compile(r"^[\w][\w \-&'/().]{1,79}$", re.UNICODE)


#: How many members one group's detail carries. A group is a set somebody
#: manages, not a directory — `/admin/users` filtered by group is the place to
#: read a long one.
MAX_MEMBERS = 200


def _slug(name: str) -> str:
    """The stable handle for a name.

    Derived rather than asked for: a URL and an integration hold on to a slug,
    and two places to write "on-call" is two places for them to disagree.
    """
    cleaned = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    return cleaned or "group"


def _checked_name(value: Any) -> str:
    name = str(value or "").strip()
    if not _NAME.match(name):
        raise ValidationError(
            "A group needs a name of 2 to 80 characters, letters or digits first.",
            details={"value": name},
        )
    return name


def _checked_kind(value: Any) -> str:
    kind = str(value or "TEAM").strip().upper()
    if kind not in vocabulary.GROUP_KIND:
        raise ValidationError(
            f"{kind!r} is not a kind of group.",
            details={"value": kind, "allowed": list(vocabulary.GROUP_KIND)},
        )
    return kind


def _checked_grants(value: Any) -> list[str]:
    """The permissions a group may grant, refusing anything unrecognised.

    A group granting `records.expport` grants nothing, and looks identical in
    every screen to one that works — the quietest possible way to believe
    somebody has access they do not. The near-misses are named because the
    cause is almost always a typo.
    """
    if value is None:
        return []
    if not isinstance(value, list):
        raise ValidationError("permissions must be a list of permission codes.")

    wanted = [str(item).strip() for item in value if str(item).strip()]
    unknown = [code for code in wanted if code not in ALL_PERMISSIONS]
    if unknown:
        raise ValidationError(
            f"No endpoint checks for {', '.join(sorted(unknown))}.",
            details={
                "unknown": sorted(unknown),
                "did_you_mean": sorted(
                    {
                        known
                        for code in unknown
                        for known in ALL_PERMISSIONS
                        if known.split(".")[0] == code.split(".")[0]
                    }
                )[:6],
            },
        )
    # Ordered and deduplicated, so two groups granting the same set store the
    # same array and a diff between them is about the permissions.
    return sorted(set(wanted))
