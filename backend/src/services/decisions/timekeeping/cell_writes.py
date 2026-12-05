"""Writing one cell of the weekly timesheet."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core.http.errors import ConflictError
from src.core.utils.pagination import parse_uuid
from src.models.decisions.timekeeping import TimeEntry
from src.services.decisions.timekeeping.common import TRACK, _day, _minutes, _refuse_if_locked
from src.services.decisions.timekeeping.entry_rows import subject_info
from src.services.decisions.timekeeping.weekly import week
from src.core.utils.cleaners import string_of
from src.core.utils.value_cleaners import flag_of


def set_cell(session, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Make one cell of the grid add up to what was typed.

    The difference goes into a single GRID entry for that cell. Time a timer or
    a manual entry already put there is left alone — those carry notes and
    start times somebody may need — so a cell cannot be typed below them; the
    answer says so and points at the entries.
    """
    principal.require(TRACK)
    subject_type = string_of(payload.get("subject_type"), field="subject_type")
    info = subject_info(session, subject_type, payload.get("subject_id"))
    subject_id = parse_uuid(payload.get("subject_id"), field="subject_id")
    day = _day(payload.get("date"), field="date")
    target = _minutes(payload.get("minutes"))
    _refuse_if_locked(session, principal.user_id, day)

    in_cell = session.scalars(
        select(TimeEntry).where(
            TimeEntry.user_id == principal.user_id, TimeEntry.subject_type == subject_type,
            TimeEntry.subject_id == subject_id, TimeEntry.work_date == day,
        )
    ).all()
    if any(entry.ended_at is None and entry.source == "TIMER" for entry in in_cell):
        raise ConflictError("A timer is running in this cell; stop it first.")
    fixed = sum(entry.minutes for entry in in_cell if entry.source != "GRID")
    grid = [entry for entry in in_cell if entry.source == "GRID"]
    if target < fixed:
        raise ConflictError(
            f"{fixed} minutes here come from timed or typed entries; edit those to go lower.",
            details={"fixed_minutes": fixed},
        )
    wanted = target - fixed
    for extra in grid[1:]:
        session.delete(extra)
    if wanted == 0:
        if grid:
            session.delete(grid[0])
    elif grid:
        grid[0].minutes = wanted
    else:
        session.add(TimeEntry(
            user_id=principal.user_id, subject_type=subject_type, subject_id=subject_id,
            subject_label=info["label"][:240], project_id=info["project_id"],
            customer_id=info["customer_id"], work_date=day, minutes=wanted,
            billable=flag_of(payload.get("billable"), field="billable", default=True), source="GRID",
        ))
    session.flush()
    return week(session, {"week": day.isoformat()}, principal=principal)
