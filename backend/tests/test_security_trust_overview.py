"""The reader's own security page (§41): sessions, sign-ins, and enforcement: security trust overview."""

from __future__ import annotations

from sqlalchemy import select

from src.core.data.db import session_scope
from src.services.people import security as service
from tests.security_support import (  # noqa: F401
    SECURITY,
    _authenticate,
    _tokens,
    pytestmark,
)


def test_somebody_elses_event_cannot_be_resolved(client, monkeypatch):
    from src.models.identity import SecurityEvent, User

    headers, _sid = _authenticate(monkeypatch, "analyst", "analyst")
    with session_scope() as session:
        me = session.scalar(select(User).where(User.username == "analyst"))
        theirs = session.scalar(
            select(SecurityEvent).where(SecurityEvent.user_id != me.id).limit(1)
        )
    assert theirs is not None, "the seed has no other people's events"

    # 404 rather than 403: the reply must not confirm the event exists.
    answer = client.put(
        f"{SECURITY}/events/{theirs.id}", json={"resolved": True}, headers=headers
    )
    assert answer.status_code == 404


def test_the_overview_answers_is_anything_wrong(client, monkeypatch):
    headers, _sid = _authenticate(monkeypatch, "admin", "administrator")
    body = client.get(f"{SECURITY}/overview", headers=headers).get_json()

    assert body["window_days"] == service.HISTORY_DAYS
    assert body["active_sessions"] >= 1, "the request's own session is one"
    assert body["current_known"] is True
    # The one number that earns a sentence at the top of the page, derived
    # rather than left to the reader's arithmetic.
    assert body["failures_worth_saying"] is (
        body["failed_sign_ins"] >= service.FAILURES_WORTH_SAYING
    )


def test_the_overview_counts_only_this_account(client, monkeypatch):
    headers, _sid = _authenticate(monkeypatch, "analyst", "analyst")
    mine = client.get(f"{SECURITY}/overview", headers=headers).get_json()

    from src.models.identity import LoginEvent

    with session_scope() as session:
        everyone = session.scalar(
            select(__import__("sqlalchemy").func.count())
            .select_from(LoginEvent)
            .where(LoginEvent.result != "SUCCESS")
        )
    assert everyone > mine["failed_sign_ins"], "the count is not scoped to this account"
