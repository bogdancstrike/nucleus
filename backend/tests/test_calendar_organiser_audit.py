"""The calendar (§19): calendar organiser audit."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from src.core.data.db import session_scope
from src.services.work import calendar as service
from tests.calendar_support import EVENTS, _authenticate  # noqa: F401


@pytest.mark.database
def test_editing_a_series_is_audited_and_says_it_changed_the_series(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    created = client.post(
        EVENTS,
        json={
            "title": "Calendar test — audited",
            "starts_at": "2027-05-14T09:00:00+00:00",
            "ends_at": "2027-05-14T10:00:00+00:00",
            "location": "Room Aurora (4)",
        },
        headers=headers,
    ).get_json()

    client.put(
        f"{EVENTS}/{created['id']}", json={"location": "Room Basalt (8)"}, headers=headers
    )

    from src.models.platform import AuditLog

    with session_scope() as session:
        entry = session.scalars(
            select(AuditLog)
            .where(
                AuditLog.resource_type == "calendar_event",
                AuditLog.resource_id == created["id"],
                AuditLog.action == "calendar.update",
            )
            .order_by(AuditLog.occurred_at.desc())
        ).first()
    assert entry is not None
    assert entry.state_before["location"] == "Room Aurora (4)"
    assert entry.state_after["location"] == "Room Basalt (8)"


@pytest.mark.database
def test_an_occurrence_id_is_accepted_wherever_an_event_id_is(client, monkeypatch):
    """The grid hands back the id it was given, and making every call site
    remember to split on the colon is a bug waiting for the one that forgets."""
    headers = _authenticate(monkeypatch)
    created = client.post(
        EVENTS,
        json={
            "title": "Calendar test — occurrence id",
            "starts_at": "2027-05-17T09:00:00+00:00",
            "ends_at": "2027-05-17T09:30:00+00:00",
            "recurrence": {"freq": "WEEKLY", "interval": 1, "byday": ["MO"]},
            "recurrence_until": "2027-06-30T00:00:00+00:00",
        },
        headers=headers,
    ).get_json()

    answer = client.get(f"{EVENTS}?from=2027-05-01&to=2027-06-01", headers=headers).get_json()
    occurrence = next(
        item for item in answer["items"] if item["title"] == "Calendar test — occurrence id"
    )
    assert ":" in occurrence["id"]

    # `_event` resolves it to the series it belongs to.
    with session_scope() as session:
        row = service._event(session, occurrence["id"])
    assert str(row.id) == created["id"]
