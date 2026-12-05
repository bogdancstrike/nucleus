"""Setting and clearing a template's recurrence."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core import audit
from src.core.utils.clock import now
from src.core.http.errors import ValidationError
from src.services.work.sprints import MANAGE
from src.services.work.task_templates.template_store import FREQUENCIES, UNITS
from src.services.work.timeline import _task, as_day
from src.services.work.task_templates.recurrence_rules import describe_rule, next_after
from src.core.utils.cleaners import string_of
from src.core.utils.value_cleaners import flag_of


def set_recurrence(session, task_id: Any, payload: Any, *, principal) -> dict[str, Any]:
    from src.models.work.templates import TaskRecurrence

    principal.require(MANAGE)
    task = _task(session, task_id)
    body = payload if isinstance(payload, dict) else {}
    frequency = (string_of(body.get("frequency"), field="frequency") or "WEEKLY").upper()
    if frequency not in FREQUENCIES:
        raise ValidationError(f"A task recurs {', '.join(FREQUENCIES).lower()}.", details={"frequency": frequency})
    try:
        raw_interval = body.get("interval")
        interval = 1 if raw_interval in (None, "") else int(raw_interval)
    except (TypeError, ValueError) as exc:
        raise ValidationError("The interval is a whole number.", details={"interval": body.get("interval")}) from exc
    if not 1 <= interval <= 365:
        raise ValidationError("The interval is between 1 and 365.", details={"interval": interval})
    unit = (string_of(body.get("unit"), field="unit") or "DAY").upper()
    if unit not in UNITS:
        raise ValidationError("A custom rule counts days or weeks.", details={"unit": unit})
    weekdays = body.get("weekdays") or []
    if not isinstance(weekdays, list) or any(not isinstance(item, int) or not 0 <= item <= 6 for item in weekdays):
        raise ValidationError("Weekdays are numbers from 0 (Monday) to 6.", details={"weekdays": weekdays})
    month_day = body.get("month_day")
    if frequency == "MONTHLY":
        try:
            month_day = int(month_day or as_day(task.due_date or task.created_at).day)
        except (TypeError, ValueError) as exc:
            raise ValidationError("The day of the month is a number.", details={"month_day": month_day}) from exc
        if not 1 <= month_day <= 31:
            raise ValidationError("The day of the month is between 1 and 31.", details={"month_day": month_day})
    else:
        month_day = None

    rule = session.scalars(select(TaskRecurrence).where(TaskRecurrence.task_id == task.id)).first()
    if rule is None:
        rule = TaskRecurrence(task_id=task.id, created_by_id=principal.user_id, occurrences=0)
        session.add(rule)
    rule.frequency = frequency
    rule.interval = interval
    rule.unit = unit
    rule.weekdays = sorted(set(weekdays)) or None
    rule.month_day = month_day
    rule.until = as_day(body.get("until"))
    rule.active = flag_of(body.get("active"), field="active", default=True)
    anchor = task.due_date or task.start_date or now()
    rule.next_run_at = next_after(rule, max(anchor, now()) if anchor.tzinfo else now()) if rule.active else None
    session.flush()
    audit.record(
        session, action="UPDATE", resource_type="task", resource_id=task.id,
        resource_label=task.reference, principal=principal,
        after={"recurrence": describe_rule(rule)["summary"]},
        message=f"set {task.reference} to recur: {describe_rule(rule)['summary'].lower()}",
    )
    return {"recurrence": describe_rule(rule)}


def clear_recurrence(session, task_id: Any, *, principal) -> dict[str, Any]:
    from src.models.work.templates import TaskRecurrence

    principal.require(MANAGE)
    task = _task(session, task_id)
    rule = session.scalars(select(TaskRecurrence).where(TaskRecurrence.task_id == task.id)).first()
    if rule is not None:
        session.delete(rule)
        session.flush()
        audit.record(
            session, action="UPDATE", resource_type="task", resource_id=task.id,
            resource_label=task.reference, principal=principal,
            message=f"{task.reference} no longer recurs",
        )
    return {"recurrence": None}
