"""Expanding a repeating event into the occurrences inside a window."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from src.core.vocabulary import EVENT_FREQUENCY
from src.models.business import CalendarEvent
from src.services.work.calendar.series_rules import _series, _weekdays


#: Occurrences one series will contribute to one window. A daily series across
#: the maximum window reaches 400, so this only bites on a malformed rule —
#: which is the case worth bounding.
MAX_OCCURRENCES = 500


@dataclass(frozen=True)
class Occurrence:
    """One appearance of an event in a window.

    Frozen, and holding the row rather than copying its fields: an occurrence
    is a *view* of an event at a moment, and a dataclass that duplicated the
    event's columns would be a second place for the two to disagree about the
    title.
    """

    event: CalendarEvent
    starts_at: datetime
    ends_at: datetime

    @property
    def id(self) -> str:
        return f"{self.event.id}:{self.starts_at.isoformat()}"


def _expand(row: CalendarEvent, start: datetime, end: datetime) -> list[Occurrence]:
    """Every occurrence of one event inside the window.

    A single event contributes at most one; a series contributes its starts
    stepped by the rule. The event's own duration is carried forward rather
    than recomputed, so a 90-minute meeting stays 90 minutes on every
    occurrence — including across a daylight-saving change, where recomputing
    an end time from a wall clock would silently shorten one of them.
    """
    duration = (row.ends_at - row.starts_at) if row.ends_at and row.starts_at else timedelta(0)
    rule = row.recurrence if isinstance(row.recurrence, dict) else None

    if not rule:
        overlaps = row.starts_at < end and (row.starts_at + duration) > start
        return [Occurrence(row, row.starts_at, row.starts_at + duration)] if overlaps else []

    frequency = str(rule.get("freq") or "").upper()
    if frequency not in EVENT_FREQUENCY:
        # A rule this module cannot read is treated as no rule at all: showing
        # the first occurrence is wrong in a small way, and showing nothing is
        # wrong in the way that loses somebody's meeting.
        return _expand_single(row, duration, start, end)

    interval = max(int(rule.get("interval") or 1), 1)
    days = _weekdays(rule.get("byday"))
    stop = min(end, row.recurrence_until + duration) if row.recurrence_until else end

    found: list[Occurrence] = []
    for moment in _series(row.starts_at, frequency, interval, days, stop):
        if len(found) >= MAX_OCCURRENCES:
            break
        if moment >= stop:
            break
        if moment < end and (moment + duration) > start:
            found.append(Occurrence(row, moment, moment + duration))
    return found


def _expand_single(
    row: CalendarEvent, duration: timedelta, start: datetime, end: datetime
) -> list[Occurrence]:
    overlaps = row.starts_at < end and (row.starts_at + duration) > start
    return [Occurrence(row, row.starts_at, row.starts_at + duration)] if overlaps else []
