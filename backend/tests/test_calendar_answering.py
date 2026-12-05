"""The calendar (§19): calendar answering."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from src.core.data.db import session_scope
from tests.calendar_support import EVENTS, _authenticate  # noqa: F401


@pytest.mark.database
def test_answering_an_invitation_needs_only_the_read_permission(client, monkeypatch):
    """Answering is not editing a calendar. A viewer holds `calendar.view` and
    not `calendar.manage`, and has to be able to say they are coming."""
    headers = _authenticate(monkeypatch)

    from src.models.identity import User

    with session_scope() as session:
        viewer = session.scalars(select(User).where(User.username == "user")).first()
        invitee = str(viewer.id)

    created = client.post(
        EVENTS,
        json={
            "title": "Calendar test — viewer answers",
            "starts_at": "2027-05-08T09:00:00+00:00",
            "ends_at": "2027-05-08T10:00:00+00:00",
            "participants": [{"user_id": invitee}],
        },
        headers=headers,
    ).get_json()

    as_viewer = _authenticate(monkeypatch, "user", "user")
    # They cannot write to the calendar…
    assert client.post(
        EVENTS,
        json={"title": "no", "starts_at": "2027-05-09T09:00:00Z", "ends_at": "2027-05-09T10:00:00Z"},
        headers=as_viewer,
    ).status_code == 403
    # …and can still answer their own invitation.
    assert client.post(
        f"{EVENTS}/{created['id']}/respond", json={"response": "DECLINED"}, headers=as_viewer
    ).status_code == 200
