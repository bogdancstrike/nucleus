"""The calendar (§19): calendar repeating events."""

from __future__ import annotations

import pytest

from tests.calendar_support import EVENTS, _authenticate  # noqa: F401


@pytest.mark.database
def test_a_created_event_appears_in_the_window_it_falls_in(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    created = client.post(
        EVENTS,
        json={
            "title": "Calendar test — one off",
            "category": "REVIEW",
            "starts_at": "2027-05-10T09:00:00+00:00",
            "ends_at": "2027-05-10T10:00:00+00:00",
        },
        headers=headers,
    )
    assert created.status_code == 201, created.get_data(as_text=True)

    answer = client.get(f"{EVENTS}?from=2027-05-01&to=2027-06-01", headers=headers).get_json()
    titles = [item["title"] for item in answer["items"]]
    assert "Calendar test — one off" in titles

    # And not in a neighbouring month.
    other = client.get(f"{EVENTS}?from=2027-06-01&to=2027-07-01", headers=headers).get_json()
    assert "Calendar test — one off" not in [item["title"] for item in other["items"]]


@pytest.mark.database
def test_a_created_series_is_expanded_by_the_server(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    created = client.post(
        EVENTS,
        json={
            "title": "Calendar test — weekly",
            "starts_at": "2027-05-03T09:00:00+00:00",
            "ends_at": "2027-05-03T09:30:00+00:00",
            "recurrence": {"freq": "WEEKLY", "interval": 1, "byday": ["MO"]},
            "recurrence_until": "2027-05-31T00:00:00+00:00",
        },
        headers=headers,
    ).get_json()
    assert created["recurrence_text"] == "every week on Monday, until 2027-05-31"

    answer = client.get(f"{EVENTS}?from=2027-05-01&to=2027-06-01", headers=headers).get_json()
    mine = [item for item in answer["items"] if item["title"] == "Calendar test — weekly"]
    assert [item["day"] for item in mine] == [
        "2027-05-03", "2027-05-10", "2027-05-17", "2027-05-24",
    ]
    # Each occurrence names its series, and says it is one.
    assert {item["event_id"] for item in mine} == {created["id"]}
    assert all(item["is_occurrence"] for item in mine)


@pytest.mark.database
def test_a_repeat_the_expander_cannot_read_is_refused_on_write(client, monkeypatch):
    """Because a rule it cannot read produces a series nobody ever sees."""
    headers = _authenticate(monkeypatch)
    response = client.post(
        EVENTS,
        json={
            "title": "Calendar test — bad rule",
            "starts_at": "2027-05-03T09:00:00+00:00",
            "ends_at": "2027-05-03T09:30:00+00:00",
            "recurrence": {"freq": "HOURLY"},
        },
        headers=headers,
    )
    assert response.status_code == 400
    assert "daily, weekly or monthly" in response.get_json()["message"]


@pytest.mark.database
def test_an_event_has_to_end_after_it_starts(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    response = client.post(
        EVENTS,
        json={
            "title": "Calendar test — backwards",
            "starts_at": "2027-05-03T10:00:00+00:00",
            "ends_at": "2027-05-03T09:00:00+00:00",
        },
        headers=headers,
    )
    assert response.status_code == 400
    assert "end after it starts" in response.get_json()["message"]


@pytest.mark.database
def test_the_organiser_is_a_participant_and_has_accepted(client, monkeypatch):
    """Somebody who called the meeting has plainly said they are coming."""
    headers = _authenticate(monkeypatch)
    created = client.post(
        EVENTS,
        json={
            "title": "Calendar test — organiser",
            "starts_at": "2027-05-04T09:00:00+00:00",
            "ends_at": "2027-05-04T10:00:00+00:00",
        },
        headers=headers,
    ).get_json()

    assert created["involves_me"] is True
    assert created["my_response"] == "ACCEPTED"
