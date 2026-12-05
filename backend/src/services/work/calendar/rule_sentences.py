"""Recurrence rules read aloud, and an event's audit state."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from src.core.utils.clock import iso
from src.core.vocabulary import EVENT_FREQUENCY
from src.models.business import CalendarEvent


def _audit_state(row: CalendarEvent) -> dict[str, Any]:
    """What an audit entry keeps of an event: the parts somebody argues about.

    The attendee list is reduced to its ids and answers. Keeping the whole
    thing would put a name and an email address into every audit row that
    touched the event, which is a copy of the directory growing in a table
    nobody deletes from.
    """
    return {
        "title": row.title,
        "category": row.category,
        "status": row.status,
        "location": row.location,
        "starts_at": iso(row.starts_at),
        "ends_at": iso(row.ends_at),
        "all_day": bool(row.all_day),
        "recurrence_text": describe(row.recurrence, row.recurrence_until),
        "participants": [
            {"user_id": entry.get("user_id"), "response": entry.get("response")}
            for entry in (row.participants or [])
            if isinstance(entry, dict)
        ],
    }


def describe(rule: Any, until: datetime | None = None) -> str:
    """A repeat, in words — "every Tuesday and Thursday, until 3 June".

    Rendered on the server for the same reason the query inspector's text is
    (§51): the sentence a reader checks against has to come from the same place
    the expansion does, or the two will disagree about what "every third week"
    means and only one of them will be right.
    """
    if not isinstance(rule, dict):
        return ""
    frequency = str(rule.get("freq") or "").upper()
    if frequency not in EVENT_FREQUENCY:
        return ""
    interval = max(int(rule.get("interval") or 1), 1)

    names = {
        "MO": "Monday", "TU": "Tuesday", "WE": "Wednesday", "TH": "Thursday",
        "FR": "Friday", "SA": "Saturday", "SU": "Sunday",
    }
    days = [names[code] for code in (rule.get("byday") or []) if code in names]

    if frequency == "DAILY":
        text = "every day" if interval == 1 else f"every {_ordinal(interval)} day"
    elif frequency == "WEEKLY":
        every = "every week" if interval == 1 else f"every {_ordinal(interval)} week"
        text = f"{every} on {_list(days)}" if days else every
    else:
        text = "every month" if interval == 1 else f"every {_ordinal(interval)} month"

    if until is not None:
        text += f", until {until.date().isoformat()}"
    return text


def _ordinal(number: int) -> str:
    words = {2: "second", 3: "third", 4: "fourth"}
    return words.get(number, f"{number}th")


def _list(items: list[str]) -> str:
    if len(items) <= 1:
        return "".join(items)
    return f"{', '.join(items[:-1])} and {items[-1]}"
