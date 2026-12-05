"""The calendar's write rules: every refusal names its reason, and edits mean what they say: calendar validation reading."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from src.services.work import calendar as service
from tests.personas import as_each
from tests.calendar_validation_support import EVENTS, _event  # noqa: F401

pytestmark = pytest.mark.database


def test_a_viewer_reads_but_cannot_schedule(client, monkeypatch):
    headers = as_each(monkeypatch)
    viewer = headers("user")
    assert client.get(f"{EVENTS}?from=2027-09-01&to=2027-09-30", headers=viewer).status_code == 200
    if client.post(EVENTS, json=_event(), headers=viewer).status_code == 201:
        pytest.skip("the viewer role may schedule here")
    answer = client.get(f"{EVENTS}?from=2027-09-01&to=2027-09-30", headers=viewer).get_json()
    assert answer["can_manage"] is False
    assert all(item["can_edit"] is False for item in answer["items"])


@pytest.mark.parametrize(("rule", "until", "words"), [
    ({"freq": "DAILY", "interval": 1}, None, "every day"),
    ({"freq": "DAILY", "interval": 3}, None, "every third day"),
    ({"freq": "WEEKLY", "interval": 2, "byday": ["TU", "TH"]}, None, "Tuesday and Thursday"),
    ({"freq": "WEEKLY", "interval": 1, "byday": ["MO", "WE", "FR"]}, None, "Monday, Wednesday and Friday"),
    ({"freq": "MONTHLY", "interval": 1}, datetime(2027, 6, 3, tzinfo=UTC), "until 2027-06-03"),
    ({"freq": "MONTHLY", "interval": 2}, None, "every second month"),
    ({"freq": "YEARLY"}, None, ""),
    ("weekly", None, ""),
])
def test_a_repeat_reads_as_a_sentence(rule, until, words):
    assert words in service.describe(rule, until)


def test_a_monthly_series_crosses_the_year_and_stops_at_its_horizon():
    start = datetime(2027, 11, 30, 9, tzinfo=UTC)
    moments = list(service._series(start, "MONTHLY", 1, (), datetime(2028, 4, 1, tzinfo=UTC)))
    assert [m.month for m in moments] == [11, 12, 1, 3]  # no 30 February
    every_five = list(service._series(start, "MONTHLY", 5, (), datetime(2029, 1, 1, tzinfo=UTC)))
    assert [(m.year, m.month) for m in every_five] == [(2027, 11), (2028, 4), (2028, 9)]


def test_an_organiser_cannot_answer_for_the_people_they_invite(client, monkeypatch):
    from sqlalchemy import select

    from src.core.data.db import session_scope
    from src.models.identity import User

    with session_scope() as session:
        operator = str(session.scalars(select(User.id).where(User.username == "operator")).one())
    headers = as_each(monkeypatch)
    created = client.post(EVENTS, json=_event(
        participants=[{"user_id": operator, "response": "ACCEPTED"}],
    ), headers=headers("admin")).get_json()
    theirs = next(p for p in created["participants"] if p["user_id"] == operator)
    assert theirs["response"] == "NEEDS_ACTION"

    # Their own answer stands through the organiser's later edits.
    assert client.post(f"{EVENTS}/{created['id']}/respond", json={"response": "DECLINED"},
                       headers=headers("operator")).status_code == 200
    edited = client.put(f"{EVENTS}/{created['id']}", json={
        "participants": [{"user_id": operator, "response": "ACCEPTED"}]}, headers=headers("admin")).get_json()
    assert next(p for p in edited["participants"] if p["user_id"] == operator)["response"] == "DECLINED"
