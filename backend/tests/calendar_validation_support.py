"""Shared fixtures and helpers for the calendar validation tests."""

from __future__ import annotations

from tests.personas import PREFIX


EVENTS = f"{PREFIX}/api/calendar/events"


START = "2027-09-06T09:00:00+00:00"


END = "2027-09-06T10:00:00+00:00"


ANY_UUID = "6f1c0f0e-6a42-4b8a-9b55-3b9a3d5a1c11"


def _event(**fields):
    return {"title": "Validation probe", "starts_at": START, "ends_at": END, **fields}
