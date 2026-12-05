"""The filter clauses of the notification list and how unread is grouped."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import String, cast, func, or_

from src.core.http.errors import ValidationError


def _clauses(user_id: UUID, args) -> list:
    """Every filter the notification centre offers, as SQL predicates.

    Shared by the flat listing and the grouped one so the two can never
    disagree about what the current filter selects — a grouped view that
    counts rows the flat view excludes is a grouped view nobody believes.
    """
    from src.models.platform import Notification

    clauses = [Notification.user_id == user_id]

    read_state = str(args.get("read") or "").strip().lower()
    if str(args.get("unread") or "").lower() in ("1", "true", "yes") or read_state == "unread":
        clauses.append(Notification.is_read.is_(False))
    elif read_state == "read":
        clauses.append(Notification.is_read.is_(True))
    elif read_state not in ("", "all"):
        raise ValidationError("read must be one of: all, read, unread")

    category = args.get("category")
    if category:
        values = [value.strip().upper() for value in str(category).split(",") if value.strip()]
        clauses.append(Notification.category.in_(values))

    severity = args.get("severity")
    if severity:
        values = [value.strip().upper() for value in str(severity).split(",") if value.strip()]
        clauses.append(Notification.severity.in_(values))

    group_key = args.get("group_key")
    if group_key:
        clauses.append(Notification.group_key == str(group_key))

    term = (args.get("q") or "").strip()
    if term:
        like = f"%{term}%"
        clauses.append(or_(Notification.title.ilike(like), Notification.body.ilike(like)))

    return clauses


def _group_key(model):
    """The value rows are collapsed on.

    A row with no `group_key` is its own group rather than joining a single
    enormous "ungrouped" pile — falling back to the id is what keeps a
    one-of-a-kind notice visible instead of hidden behind a count.
    """
    return func.coalesce(model.group_key, cast(model.id, String))
