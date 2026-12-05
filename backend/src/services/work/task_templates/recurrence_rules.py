"""Recurrence rules: the next date, a description, setting and clearing them."""

from __future__ import annotations

import calendar
from datetime import date, datetime, timedelta, timezone
from typing import Any

from sqlalchemy import select

from src.services.work.sprints import READ
from src.services.work.task_templates.template_store import WEEKDAY_NAMES
from src.services.work.timeline import _task


def next_after(rule, moment: datetime) -> datetime | None:
    """The first occurrence strictly after `moment`, or None past `until`."""
    day = moment.astimezone(timezone.utc).date() if moment.tzinfo else moment.date()
    frequency = rule.frequency
    interval = max(1, int(rule.interval or 1))
    if frequency == "DAILY":
        candidate = day + timedelta(days=interval)
    elif frequency == "WEEKLY":
        weekdays = sorted(set(rule.weekdays or [])) or [day.weekday()]
        candidate = None
        for offset in range(1, 7 * interval + 8):
            probe = day + timedelta(days=offset)
            if probe.weekday() not in weekdays:
                continue
            # With an interval above one, only weeks a multiple away count.
            week_gap = (probe - timedelta(days=probe.weekday()) - (day - timedelta(days=day.weekday()))).days // 7
            if week_gap % interval == 0:
                candidate = probe
                break
    elif frequency == "MONTHLY":
        target = rule.month_day or day.day

        def on(year: int, month: int) -> date:
            return date(year, month, min(target, calendar.monthrange(year, month)[1]))

        candidate = on(day.year, day.month)
        if candidate <= day:
            year, month = day.year, day.month + interval
            while month > 12:
                year, month = year + 1, month - 12
            candidate = on(year, month)
    else:  # CUSTOM
        step = interval * (7 if rule.unit == "WEEK" else 1)
        candidate = day + timedelta(days=step)
    if candidate is None:  # pragma: no cover - a weekday is always found in range
        return None
    if rule.until and candidate > rule.until:
        return None
    return datetime.combine(candidate, datetime.min.time().replace(hour=6), tzinfo=timezone.utc)


def describe_rule(rule) -> dict[str, Any]:
    interval = max(1, int(rule.interval or 1))
    if rule.frequency == "DAILY":
        text = "Every day" if interval == 1 else f"Every {interval} days"
    elif rule.frequency == "WEEKLY":
        days = ", ".join(WEEKDAY_NAMES[item] for item in sorted(set(rule.weekdays or []))) or "the same weekday"
        text = (f"Every week on {days}" if interval == 1 else f"Every {interval} weeks on {days}")
    elif rule.frequency == "MONTHLY":
        text = (
            f"Every month on day {rule.month_day}" if interval == 1
            else f"Every {interval} months on day {rule.month_day}"
        )
    else:
        unit = "week" if rule.unit == "WEEK" else "day"
        text = f"Every {interval} {unit}{'s' if interval != 1 else ''}"
    if rule.until:
        text += f", until {rule.until.isoformat()}"
    return {
        "id": str(rule.id),
        "frequency": rule.frequency,
        "interval": interval,
        "unit": rule.unit,
        "weekdays": list(rule.weekdays or []),
        "month_day": rule.month_day,
        "until": rule.until.isoformat() if rule.until else None,
        "next_run_at": rule.next_run_at.isoformat() if rule.next_run_at else None,
        "last_run_at": rule.last_run_at.isoformat() if rule.last_run_at else None,
        "occurrences": rule.occurrences,
        "active": rule.active,
        "summary": text,
    }


def recurrence(session, task_id: Any, *, principal) -> dict[str, Any]:
    from src.models.planning_templates import TaskRecurrence

    principal.require(READ)
    task = _task(session, task_id)
    rule = session.scalars(select(TaskRecurrence).where(TaskRecurrence.task_id == task.id)).first()
    return {"recurrence": describe_rule(rule) if rule else None}
