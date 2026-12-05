"""Filling in seeded dates and ages relative to today."""

from __future__ import annotations

import random
from datetime import date, datetime, time, timedelta, timezone
from typing import Any

from sqlalchemy import select

from src.core.utils.clock import now


SEED = 20261112


def _at(day: date) -> datetime:
    return datetime.combine(day, time(0, 0), tzinfo=timezone.utc)


def _day(value: Any) -> date | None:
    if value is None:
        return None
    return value.astimezone(timezone.utc).date() if isinstance(value, datetime) else value


def _fill_dates(session) -> int:
    """Every open task gets a start date, so the timeline draws it as a bar."""
    from src.models.business import Task

    rng = random.Random(SEED + 1)
    rows = session.scalars(
        select(Task).where(Task.start_date.is_(None), Task.due_date.is_not(None), Task.deleted_at.is_(None))
    ).unique().all()
    for row in rows:
        hours = float(row.estimate_hours or 8)
        length = max(1, min(21, round(hours / 6) + rng.randint(0, 3)))
        start = _day(row.due_date) - timedelta(days=length)
        created = _day(row.created_at)
        if created and start < created:
            start = created
        row.start_date = _at(start)
    return len(rows)


def _fill_ages(session) -> int:
    """How long each card has sat in its lane — from its last plausible move."""
    from src.models.business import Task

    rng = random.Random(SEED + 2)
    rows = session.scalars(
        select(Task).where(Task.status_changed_at.is_(None), Task.deleted_at.is_(None))
    ).unique().all()
    anchor = now()
    for row in rows:
        lower = row.started_at or row.created_at or anchor - timedelta(days=30)
        if row.completed_at:
            row.status_changed_at = row.completed_at
            continue
        span = max(0, int((anchor - lower).total_seconds()))
        moved = lower + timedelta(seconds=rng.randint(0, span)) if span else lower
        # Most cards moved recently; a few have been stuck a long while.
        if rng.random() < 0.7:
            moved = max(moved, anchor - timedelta(days=rng.randint(0, 6), hours=rng.randint(0, 20)))
        row.status_changed_at = moved
    return len(rows)
