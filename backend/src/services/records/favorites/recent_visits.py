"""Recording a visit to a record, and keeping the recent list short."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core.utils.clock import now
from src.core.http.errors import ValidationError
from src.models.personal import RecentItem
from src.services.records.favorites.favorite_state import MAX_RECENTS
from src.services.records.favorites.recent_items import recents
from src.core.utils.cleaners import string_of


def visit(session, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Record that this person looked at something.

    Upserted on `(user, type, id)` — the table's own unique constraint — so a
    place somebody works accumulates a visit count rather than fifty rows.
    Trimmed to `MAX_RECENTS`, because a recents list is a by-product and an
    unbounded by-product is a table that only grows.
    """
    body = payload if isinstance(payload, dict) else {}
    resource_type = string_of(body.get("resource_type"), field="resource_type").strip()
    resource_id = string_of(body.get("resource_id"), field="resource_id").strip()
    label = string_of(body.get("label"), field="label").strip()
    url = string_of(body.get("url"), field="url").strip()

    if not (resource_type and resource_id and label and url):
        raise ValidationError("A visit needs a type, an id, a name and an address.")

    row = session.scalar(
        select(RecentItem).where(
            RecentItem.user_id == principal.user_id,
            RecentItem.resource_type == resource_type,
            RecentItem.resource_id == resource_id,
        )
    )
    moment = now()
    if row is None:
        session.add(
            RecentItem(
                user_id=principal.user_id,
                resource_type=resource_type,
                resource_id=resource_id,
                label=label[:240],
                url=url[:500],
                icon=string_of(body.get("icon"), field="icon") or None,
                visited_at=moment,
                visit_count=1,
            )
        )
    else:
        row.visited_at = moment
        row.visit_count += 1
        # Kept fresh, so a renamed record does not sit in the list under its
        # old name.
        row.label = label[:240] or row.label
        row.url = url[:500] or row.url

    session.flush()
    _trim_recents(session, principal)
    session.commit()
    return recents(session, principal=principal)


def _trim_recents(session, principal) -> None:
    """Keep the newest `MAX_RECENTS` and drop the rest."""
    keep = [
        row[0]
        for row in session.execute(
            select(RecentItem.id)
            .where(RecentItem.user_id == principal.user_id)
            .order_by(RecentItem.visited_at.desc())
            .limit(MAX_RECENTS)
        ).all()
    ]
    if not keep:
        return
    stale = session.scalars(
        select(RecentItem).where(
            RecentItem.user_id == principal.user_id, RecentItem.id.notin_(keep)
        )
    ).all()
    for row in stale:
        session.delete(row)
    if stale:
        session.flush()
