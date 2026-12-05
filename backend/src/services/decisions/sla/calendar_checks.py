"""Validating a business-hours calendar."""

from __future__ import annotations

from datetime import date
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from src.core.http.errors import ValidationError
from src.models.decisions.sla import BusinessCalendar
from src.services.decisions.sla.business_hours import DAYS, _parse_hm
from src.core.utils.cleaners import string_of
from src.core.utils.value_cleaners import flag_of


def _checked_calendar(payload: dict[str, Any], row: BusinessCalendar) -> None:
    name = string_of(payload.get("name", row.name or ""), field="name").strip()
    if not name:
        raise ValidationError("Give the calendar a name.", details={"field": "name"})
    row.name = name[:120]
    zone = string_of(payload.get("timezone", row.timezone or "UTC"), field="timezone")
    try:
        ZoneInfo(zone)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ValidationError(f"{zone!r} is not a time zone.", details={"field": "timezone"}) from exc
    row.timezone = zone
    hours_in = payload.get("hours", row.hours or {}) or {}
    hours: dict[str, list[list[str]]] = {}
    for day in DAYS:
        spans = []
        for pair in hours_in.get(day, []) or []:
            try:
                start, end = _parse_hm(pair[0]), _parse_hm(pair[1])
            except (TypeError, ValueError, IndexError) as exc:
                raise ValidationError(f"{day}: times look like 09:00.", details={"field": f"hours.{day}"}) from exc
            if end <= start and not (end.hour == 0 and end.minute == 0):
                raise ValidationError(f"{day}: a span must end after it starts.", details={"field": f"hours.{day}"})
            spans.append([start.strftime("%H:%M"), end.strftime("%H:%M")])
        hours[day] = sorted(spans)
    if not any(hours.values()):
        raise ValidationError("A calendar needs at least one working span.", details={"field": "hours"})
    row.hours = hours
    holidays = []
    for item in payload.get("holidays", row.holidays or []) or []:
        try:
            day = date.fromisoformat(str((item or {}).get("date")))
        except (TypeError, ValueError) as exc:
            raise ValidationError("Holidays need a date (YYYY-MM-DD).", details={"field": "holidays"}) from exc
        holidays.append({"date": day.isoformat(), "name": str((item or {}).get("name") or "Holiday")[:80]})
    row.holidays = sorted(holidays, key=lambda item: item["date"])
    if "is_default" in payload:
        row.is_default = flag_of(payload.get("is_default"), field="is_default")
