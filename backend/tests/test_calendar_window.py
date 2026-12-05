"""The calendar (§19): calendar window."""

from __future__ import annotations

from datetime import datetime

import pytest

from src.services.work import calendar as service
from tests.calendar_support import EVENTS, UTC, _authenticate, _occurrence  # noqa: F401


def test_a_repeat_is_described_by_the_module_that_expands_it():
    """So the sentence a reader checks against cannot disagree with the grid."""
    assert service.describe({"freq": "WEEKLY", "interval": 1, "byday": ["TU", "TH"]}) == (
        "every week on Tuesday and Thursday"
    )
    assert service.describe({"freq": "WEEKLY", "interval": 2, "byday": ["MO"]}) == (
        "every second week on Monday"
    )
    assert service.describe({"freq": "DAILY", "interval": 1}) == "every day"
    assert service.describe({"freq": "MONTHLY", "interval": 3}) == "every third month"
    assert service.describe(None) == ""
    assert service.describe({"freq": "HOURLY"}) == ""


def test_a_described_repeat_names_its_horizon():
    text = service.describe(
        {"freq": "DAILY", "interval": 1}, datetime(2026, 6, 3, tzinfo=UTC)
    )
    assert text == "every day, until 2026-06-03"


def test_two_of_my_overlapping_events_name_each_other():
    from uuid import uuid4

    me = uuid4()
    first = _occurrence("Design review", datetime(2026, 3, 10, 9, tzinfo=UTC), 60, user=me)
    second = _occurrence("Standup", datetime(2026, 3, 10, 9, 30, tzinfo=UTC), 30, user=me)

    clashes = service._clashes([first, second], me)
    # Named, not counted: "clashes with the Design review" is actionable and
    # "1 clash" sends somebody hunting for it.
    assert clashes[first.id] == ("Standup",)
    assert clashes[second.id] == ("Design review",)


def test_events_that_merely_touch_do_not_clash():
    from uuid import uuid4

    me = uuid4()
    first = _occurrence("Earlier", datetime(2026, 3, 10, 9, tzinfo=UTC), 60, user=me)
    second = _occurrence("Later", datetime(2026, 3, 10, 10, tzinfo=UTC), 30, user=me)
    assert service._clashes([first, second], me) == {}


def test_an_all_day_marker_is_not_a_double_booking():
    """A public holiday overlapping every meeting in it would flag the week."""
    from uuid import uuid4

    me = uuid4()
    holiday = _occurrence(
        "Public holiday", datetime(2026, 3, 10, tzinfo=UTC), 60 * 24, user=me, all_day=True
    )
    meeting = _occurrence("Standup", datetime(2026, 3, 10, 9, tzinfo=UTC), 30, user=me)
    assert service._clashes([holiday, meeting], me) == {}


def test_a_clash_is_a_fact_about_a_reader_and_not_about_a_pair():
    from uuid import uuid4

    me, somebody = uuid4(), uuid4()
    theirs = _occurrence("Their review", datetime(2026, 3, 10, 9, tzinfo=UTC), 60, user=somebody)
    also_theirs = _occurrence("Their standup", datetime(2026, 3, 10, 9, 30, tzinfo=UTC), 30, user=somebody)
    # Two events overlapping in somebody else's week are none of my business.
    assert service._clashes([theirs, also_theirs], me) == {}


@pytest.mark.database
def test_the_calendar_endpoints_need_a_bearer_token(client):
    assert client.get(EVENTS).status_code == 401


@pytest.mark.database
def test_a_window_is_a_required_range(client, monkeypatch):
    """Not defaulted to "everything": that answer expands every series the
    database holds to draw one month."""
    headers = _authenticate(monkeypatch)
    response = client.get(EVENTS, headers=headers)
    assert response.status_code == 400
    assert "from" in response.get_json()["message"]


@pytest.mark.database
def test_a_window_wider_than_the_cap_is_refused_with_the_reason(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    response = client.get(
        f"{EVENTS}?from=2020-01-01&to=2030-01-01", headers=headers
    )
    assert response.status_code == 400
    body = response.get_json()
    assert "at most" in body["message"]
    assert body["details"]["days"] > service.MAX_WINDOW_DAYS


@pytest.mark.database
def test_a_backwards_window_is_refused(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    response = client.get(f"{EVENTS}?from=2026-04-01&to=2026-03-01", headers=headers)
    assert response.status_code == 400


@pytest.mark.database
def test_a_month_of_the_seeded_calendar_answers_with_its_own_totals(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    answer = client.get(f"{EVENTS}?from=2026-08-01&to=2026-10-01", headers=headers).get_json()

    assert answer["total"] == len(answer["items"])
    assert answer["counts"]["total"] == answer["total"]
    # Computed over the window rather than over a page: a calendar is not
    # paginated (§44).
    assert sum(answer["counts"]["by_category"].values()) == answer["total"]
    assert answer["categories"], "the editor renders its choices from this"
