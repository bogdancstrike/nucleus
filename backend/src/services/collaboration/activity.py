"""The activity feed (§35, §48).

Rationale: docs/architecture/backend/modules/services-collaboration-activity.md
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import func, select

from src.core.http.errors import ValidationError
from src.core.utils.pagination import envelope, parse_page
from src.core.data.query import count_of
from src.services.analytics.analysis import period_window
from src.services.collaboration.activity_access import readable_types
from src.services.collaboration.activity_entries import KINDS, _entry, _kind

VIEW_PERMISSION = "records.view"


#: How far back the feed looks by default: a feed with no window reads the
#: whole table to answer "what happened", slower every day.
DEFAULT_PERIOD = "last_30_days"


def feed(session, args, *, principal) -> dict[str, Any]:
    """One page of the feed, plus a count per kind over the whole match."""
    principal.require(VIEW_PERMISSION)
    from src.models.platform import ActivityEntry

    page = parse_page(args, default_sort="occurred_at")
    kind = _kind(args.get("kind"))
    resource_type = _resource_type(args.get("resource_type"), principal=principal)
    actor_id = (args.get("actor_id") or "").strip()
    period = (args.get("period") or DEFAULT_PERIOD).strip()

    # The window is the analysis compiler's, so "last 30 days" means the same
    # thing on this page as it does on every chart in the product.
    window = period_window(period)
    readable = readable_types(principal)  # None: every kind (`audit.view`)

    def scoped():
        statement = select(ActivityEntry)
        if readable is not None:
            statement = statement.where(ActivityEntry.resource_type.in_(sorted(readable)))
        if principal.organization_id:
            statement = statement.where(
                ActivityEntry.organization_id == principal.organization_id
            )
        if window.start is not None:
            statement = statement.where(ActivityEntry.occurred_at >= window.start)
        if window.end is not None:
            statement = statement.where(ActivityEntry.occurred_at <= window.end)
        if resource_type:
            statement = statement.where(ActivityEntry.resource_type == resource_type)
        if actor_id:
            statement = statement.where(ActivityEntry.actor_id == actor_id)
        return statement

    # Counted before the kind filter is applied, so choosing a chip does not
    # change the numbers on the other chips — a strip whose counts move when
    # you use it cannot be used to compare.
    counted = dict(
        session.execute(
            scoped()
            .with_only_columns(ActivityEntry.kind, func.count())
            .group_by(ActivityEntry.kind)
        ).all()
    )

    statement = scoped()
    if kind:
        statement = statement.where(ActivityEntry.kind == kind)

    ordered = statement.order_by(
        ActivityEntry.occurred_at.asc() if page.order == "asc"
        else ActivityEntry.occurred_at.desc()
    )
    total = count_of(session, ordered)
    rows = session.scalars(ordered.offset(page.offset).limit(page.page_size)).all()

    return envelope(
        [_entry(row) for row in rows],
        total,
        page,
        kinds=[
            {
                "key": key,
                "label": label,
                "count": int(counted.get(key, 0)),
            }
            for key, label in KINDS
        ],
        kind=kind,
        resource_type=resource_type,
        actor_id=actor_id,
        period=window.key,
        # The whole matching set, whatever kind is chosen — so the strip can
        # say "of 1 162" rather than leaving the reader to add its chips up.
        matched=sum(int(value) for value in counted.values()),
    )


def _resource_type(raw: Any, *, principal) -> str:
    """A declared resource the reader may see, or nothing.

    Validated rather than passed through: an unknown value would produce an
    empty feed that looks like "nothing happened" instead of "you asked for a
    dataset that does not exist" (§34).
    """
    resource_type = str(raw or "").strip()
    if not resource_type:
        return ""

    from src.services.records.explorer import resources

    resource = resources().get(resource_type)
    if resource is None:
        raise ValidationError(
            "That is not a dataset.",
            details={"resource_type": resource_type, "allowed": sorted(resources())},
        )
    principal.require(resource.permission)
    return resource_type
