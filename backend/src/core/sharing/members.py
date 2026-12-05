"""Who a thing is shared with: reading, prefetching and replacing its members."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import delete, select

from src.core.http.errors import ValidationError
from src.core.utils.pagination import parse_uuid
from src.core.sharing.scopes import MAX_MEMBERS, SHARE_PERMISSION, VIEW


def member_ids(session, resource_type: str, resource_id: Any) -> list[UUID]:
    from src.models.personal import ResourceShare

    return list(session.scalars(
        select(ResourceShare.user_id).where(
            ResourceShare.resource_type == resource_type,
            ResourceShare.resource_id == str(resource_id),
        )
    ).all())


#: `session.info` key of the audiences `prefetch_members` loaded for a list.
_PREFETCHED = "nucleus.sharing.members"


def prefetch_members(session, resource_type: str, resource_ids) -> None:
    """Load the audience of a whole page of rows in one query.

    A list endpoint serialises each row with `members()`, which was one query
    per row: 18 for the seeded saved-searches drawer, one per report and per
    dashboard (docs/testing/performance.md). Calling this first makes each of
    those `members()` calls a dictionary lookup for the rest of the session.
    """
    from src.models.identity import User
    from src.models.personal import ResourceShare

    keys = [str(value) for value in dict.fromkeys(resource_ids)]
    if not keys:
        return
    found: dict[str, list[dict[str, str]]] = {key: [] for key in keys}
    rows = session.execute(
        select(ResourceShare.resource_id, User.id, User.full_name, User.email)
        .join(User, ResourceShare.user_id == User.id)
        .where(ResourceShare.resource_type == resource_type, ResourceShare.resource_id.in_(keys))
        .order_by(User.full_name)
    ).all()
    for resource_id, user_id, name, email in rows:
        found[resource_id].append({"id": str(user_id), "name": name, "email": email})
    cache = session.info.setdefault(_PREFETCHED, {})
    for key, audience in found.items():
        cache[(resource_type, key)] = audience


def members(session, resource_type: str, resource_id: Any) -> list[dict[str, str]]:
    """The audience, as people rather than ids — what a form renders."""
    from src.models.identity import User
    from src.models.personal import ResourceShare

    prefetched = session.info.get(_PREFETCHED, {}).get((resource_type, str(resource_id)))
    if prefetched is not None:
        return [dict(member) for member in prefetched]

    rows = session.execute(
        select(User.id, User.full_name, User.email)
        .join(ResourceShare, ResourceShare.user_id == User.id)
        .where(
            ResourceShare.resource_type == resource_type,
            ResourceShare.resource_id == str(resource_id),
        )
        .order_by(User.full_name)
    ).all()
    return [{"id": str(user_id), "name": name, "email": email} for user_id, name, email in rows]


def replace_members(
    session,
    resource_type: str,
    resource_id: Any,
    wanted: list[str],
    *,
    principal,
    owner_id: Any,
    share_permission: str = SHARE_PERMISSION,
) -> None:
    """Set the explicit audience, replacing whatever was there.

    Replacement rather than merge: the UI edits the whole list. *Adding*
    somebody is sharing and needs `share_permission` (`scope_of` checked it
    only when the scope changed); taking people off never does.
    """
    from src.models.identity import User
    from src.models.personal import ResourceShare

    identifiers = [parse_uuid(value, field="member_id") for value in wanted]
    # The owner already sees it; a share row for them would be a second answer
    # to the same question, and `can_edit` would then depend on which one won.
    identifiers = [value for value in dict.fromkeys(identifiers) if value != owner_id]
    if share_permission and set(identifiers) - set(member_ids(session, resource_type, resource_id)):
        principal.require(share_permission)
    present = set(session.scalars(
        select(User.id).where(
            User.id.in_(identifiers), User.deleted_at.is_(None), User.status == "ACTIVE"
        )
    ).all()) if identifiers else set()
    missing = set(identifiers) - present
    if missing:
        raise ValidationError(
            "One or more shared members do not exist.",
            details={"member_ids": sorted(map(str, missing))},
        )

    session.info.get(_PREFETCHED, {}).pop((resource_type, str(resource_id)), None)
    session.execute(delete(ResourceShare).where(
        ResourceShare.resource_type == resource_type,
        ResourceShare.resource_id == str(resource_id),
    ))
    for user_id in identifiers:
        session.add(ResourceShare(
            resource_type=resource_type,
            resource_id=str(resource_id),
            user_id=user_id,
            shared_by_id=principal.user_id,
            permission=VIEW,
        ))


def requested_members(payload: dict[str, Any]) -> list[str]:
    """The member list a payload asked for, capped and de-duplicated."""
    raw = payload.get("member_ids") or []
    if not isinstance(raw, (list, tuple)):
        raise ValidationError("member_ids must be an array of user ids.")
    return list(dict.fromkeys(str(value) for value in raw))[:MAX_MEMBERS]
