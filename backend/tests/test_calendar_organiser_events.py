"""The calendar (§19): calendar organiser events."""

from __future__ import annotations

import pytest

from src.core.data.db import session_scope
from tests.calendar_support import EVENTS, _authenticate  # noqa: F401


@pytest.mark.database
def test_only_the_organiser_changes_an_event(client, monkeypatch):
    """It sits in other people's weeks, so "anybody who may write to the
    calendar may rewrite yours" is the wrong default."""
    as_manager = _authenticate(monkeypatch, "manager", "manager")
    created = client.post(
        EVENTS,
        json={
            "title": "Calendar test — ownership",
            "starts_at": "2027-05-11T09:00:00+00:00",
            "ends_at": "2027-05-11T10:00:00+00:00",
        },
        headers=as_manager,
    ).get_json()
    assert created["can_edit"] is True

    as_operator = _authenticate(monkeypatch, "operator", "operator")
    seen = client.get(f"{EVENTS}/{created['id']}", headers=as_operator).get_json()
    # Readable, and the server says the control should not be offered (§76).
    assert seen["can_edit"] is False
    assert client.put(
        f"{EVENTS}/{created['id']}", json={"title": "Mine now"}, headers=as_operator
    ).status_code == 403


@pytest.mark.database
def test_an_administrator_can_cancel_a_meeting_whose_organiser_has_left(client, monkeypatch):
    as_manager = _authenticate(monkeypatch, "manager", "manager")
    created = client.post(
        EVENTS,
        json={
            "title": "Calendar test — admin cancels",
            "starts_at": "2027-05-12T09:00:00+00:00",
            "ends_at": "2027-05-12T10:00:00+00:00",
        },
        headers=as_manager,
    ).get_json()

    admin = _authenticate(monkeypatch, "admin", "administrator")
    assert client.delete(f"{EVENTS}/{created['id']}", headers=admin).status_code == 200


@pytest.mark.database
def test_cancelling_an_event_says_so_as_well_as_removing_it(client, monkeypatch):
    """Two different questions: the row stays for the audit trail, and anything
    still reading the event sees that it is not happening."""
    headers = _authenticate(monkeypatch)
    created = client.post(
        EVENTS,
        json={
            "title": "Calendar test — cancelled",
            "starts_at": "2027-05-13T09:00:00+00:00",
            "ends_at": "2027-05-13T10:00:00+00:00",
        },
        headers=headers,
    ).get_json()

    assert client.delete(f"{EVENTS}/{created['id']}", headers=headers).status_code == 200

    from src.models.business import CalendarEvent

    with session_scope() as session:
        row = session.get(CalendarEvent, created["id"])
        assert row.deleted_at is not None
        assert row.status == "CANCELLED"

    assert client.get(f"{EVENTS}/{created['id']}", headers=headers).status_code == 404


@pytest.mark.database
def test_the_window_can_be_narrowed_to_what_involves_me(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    everything = client.get(
        f"{EVENTS}?from=2026-08-01&to=2026-10-01", headers=headers
    ).get_json()
    mine = client.get(
        f"{EVENTS}?from=2026-08-01&to=2026-10-01&mine=1", headers=headers
    ).get_json()

    assert mine["total"] <= everything["total"]
    assert all(item["involves_me"] for item in mine["items"])


@pytest.mark.database
def test_a_category_that_does_not_exist_is_named_rather_than_ignored(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    response = client.get(
        f"{EVENTS}?from=2026-08-01&to=2026-09-01&category=PARTY", headers=headers
    )
    assert response.status_code == 400
    assert "MEETING" in response.get_json()["details"]["allowed"]
