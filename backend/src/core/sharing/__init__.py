"""One sharing model, for everything a person can save (§5, §28, §45, §46).

Rationale: docs/architecture/backend/modules/core-sharing.md
"""

from __future__ import annotations

from sqlalchemy import String, cast, or_, select

from src.core.sharing.scopes import (
    MAX_MEMBERS,
    SCOPES,
    SHARE_PERMISSION,
    VIEW,
    require_owner,
    scope_of,
)
from src.core.sharing.members import (
    _PREFETCHED,
    member_ids,
    members,
    prefetch_members,
    replace_members,
    requested_members,
)


def visibility(model, resource_type: str, principal):
    """The predicate that decides whether this reader may see a row.

    One statement, three ways in. Returned as a predicate rather than a query
    so a caller can add its own filters, ordering and paging to it.
    """
    return or_(
        model.owner_id == principal.user_id,
        model.scope == "PUBLIC",
        cast(model.id, String).in_(_shared_ids(resource_type, principal)),
    )


def _shared_ids(resource_type: str, principal):
    from src.models.personal import ResourceShare

    return select(ResourceShare.resource_id).where(
        ResourceShare.user_id == principal.user_id,
        ResourceShare.resource_type == resource_type,
        ResourceShare.permission == VIEW,
    )
