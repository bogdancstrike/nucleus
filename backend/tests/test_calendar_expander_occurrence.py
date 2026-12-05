"""The calendar (§19): calendar expander occurrence."""

from __future__ import annotations

from datetime import datetime, timedelta

from src.services.work import calendar as service
from tests.calendar_support import UTC, _Event, _starts  # noqa: F401


def test_a_series_never_starts_before_its_first_occurrence():
    """The weekly walk begins at the Monday of the first week, so a series that
    starts on a Wednesday must not yield that week's Monday."""
    event = _Event(
        datetime(2026, 3, 4, 9, tzinfo=UTC),  # Wednesday
        datetime(2026, 3, 4, 10, tzinfo=UTC),
        {"freq": "WEEKLY", "interval": 1, "byday": ["MO", "WE"]},
        datetime(2026, 3, 18, tzinfo=UTC),
    )
    found = service._expand(
        event, datetime(2026, 3, 1, tzinfo=UTC), datetime(2026, 3, 31, tzinfo=UTC)
    )
    assert _starts(found) == ["2026-03-04", "2026-03-09", "2026-03-11", "2026-03-16"]


def test_a_series_stops_at_its_horizon():
    event = _Event(
        datetime(2026, 3, 2, 9, tzinfo=UTC),
        datetime(2026, 3, 2, 10, tzinfo=UTC),
        {"freq": "DAILY", "interval": 1},
        datetime(2026, 3, 4, 9, tzinfo=UTC),
    )
    found = service._expand(
        event, datetime(2026, 3, 1, tzinfo=UTC), datetime(2026, 4, 1, tzinfo=UTC)
    )
    assert _starts(found) == ["2026-03-02", "2026-03-03", "2026-03-04"]


def test_a_rule_the_expander_cannot_read_still_shows_the_event_once():
    """Wrong in a small way beats wrong in the way that loses a meeting.

    A `freq` this module does not understand could reasonably produce nothing —
    and then an event somebody created is simply absent from their calendar,
    with no error anywhere.
    """
    event = _Event(
        datetime(2026, 3, 10, 9, tzinfo=UTC),
        datetime(2026, 3, 10, 10, tzinfo=UTC),
        {"freq": "FORTNIGHTLY-ISH", "interval": 1},
        datetime(2026, 12, 1, tzinfo=UTC),
    )
    found = service._expand(
        event, datetime(2026, 3, 1, tzinfo=UTC), datetime(2026, 4, 1, tzinfo=UTC)
    )
    assert _starts(found) == ["2026-03-10"]


def test_every_occurrence_keeps_the_events_own_duration():
    event = _Event(
        datetime(2026, 3, 2, 9, tzinfo=UTC),
        datetime(2026, 3, 2, 10, 30, tzinfo=UTC),
        {"freq": "DAILY", "interval": 1},
        datetime(2026, 3, 5, tzinfo=UTC),
    )
    found = service._expand(
        event, datetime(2026, 3, 1, tzinfo=UTC), datetime(2026, 4, 1, tzinfo=UTC)
    )
    assert {item.ends_at - item.starts_at for item in found} == {timedelta(minutes=90)}


def test_an_occurrence_id_names_its_series_and_its_moment():
    event = _Event(datetime(2026, 3, 10, 9, tzinfo=UTC), datetime(2026, 3, 10, 10, tzinfo=UTC))
    occurrence = service._expand(
        event, datetime(2026, 3, 1, tzinfo=UTC), datetime(2026, 4, 1, tzinfo=UTC)
    )[0]
    series, _, moment = occurrence.id.partition(":")
    assert series == event.id
    assert moment.startswith("2026-03-10T09:00")
