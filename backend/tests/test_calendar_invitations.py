"""The calendar (§19): calendar invitations."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from src.core.data.db import session_scope
from tests.calendar_support import EVENTS, _authenticate  # noqa: F401


@pytest.mark.database
def test_a_new_invitation_starts_unanswered_rather_than_accepted(client, monkeypatch):
    """"Has not looked yet" and "agreed to come" are different facts."""
    headers = _authenticate(monkeypatch)

    from src.models.identity import User

    with session_scope() as session:
        somebody = session.scalars(
            select(User).where(User.username == "manager")
        ).first()
        assert somebody is not None
        invitee = str(somebody.id)

    created = client.post(
        EVENTS,
        json={
            "title": "Calendar test — invitation",
            "starts_at": "2027-05-05T09:00:00+00:00",
            "ends_at": "2027-05-05T10:00:00+00:00",
            "participants": [{"user_id": invitee}],
        },
        headers=headers,
    ).get_json()

    theirs = [item for item in created["participants"] if item["user_id"] == invitee]
    assert theirs and theirs[0]["response"] == "NEEDS_ACTION"


@pytest.mark.database
def test_only_you_answer_your_own_invitation(client, monkeypatch):
    """An organiser accepting on somebody's behalf turns an attendance list
    into a guess, which is worse than an empty one."""
    headers = _authenticate(monkeypatch)

    from src.models.identity import User

    with session_scope() as session:
        manager = session.scalars(select(User).where(User.username == "manager")).first()
        invitee = str(manager.id)

    created = client.post(
        EVENTS,
        json={
            "title": "Calendar test — respond",
            "starts_at": "2027-05-06T09:00:00+00:00",
            "ends_at": "2027-05-06T10:00:00+00:00",
            "participants": [{"user_id": invitee}],
        },
        headers=headers,
    ).get_json()

    # The organiser answers, and answers only for themselves.
    mine = client.post(
        f"{EVENTS}/{created['id']}/respond", json={"response": "TENTATIVE"}, headers=headers
    )
    assert mine.status_code == 200
    body = mine.get_json()
    assert body["my_response"] == "TENTATIVE"
    theirs = [item for item in body["participants"] if item["user_id"] == invitee]
    assert theirs[0]["response"] == "NEEDS_ACTION", "the invitee's answer is not the organiser's"

    # And the invitee answers for themselves, through the same endpoint.
    as_manager = _authenticate(monkeypatch, "manager", "manager")
    answered = client.post(
        f"{EVENTS}/{created['id']}/respond", json={"response": "ACCEPTED"}, headers=as_manager
    ).get_json()
    assert answered["my_response"] == "ACCEPTED"


@pytest.mark.database
def test_somebody_who_was_not_invited_cannot_answer(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    created = client.post(
        EVENTS,
        json={
            "title": "Calendar test — uninvited",
            "starts_at": "2027-05-07T09:00:00+00:00",
            "ends_at": "2027-05-07T10:00:00+00:00",
        },
        headers=headers,
    ).get_json()

    outsider = _authenticate(monkeypatch, "operator", "operator")
    response = client.post(
        f"{EVENTS}/{created['id']}/respond", json={"response": "ACCEPTED"}, headers=outsider
    )
    assert response.status_code == 403
    assert "not invited" in response.get_json()["message"]
