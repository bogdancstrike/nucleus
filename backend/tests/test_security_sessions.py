"""The reader's own security page (§41): sessions, sign-ins, and enforcement: security sessions."""

from __future__ import annotations

from sqlalchemy import select

from src.core.utils.clock import now
from src.core.data.db import session_scope
from src.services.people import security as service
from tests.security_support import (  # noqa: F401
    _Session,
    _authenticate,
    _sessions,
    _tokens,
    pytestmark,
)


def test_revoked_expired_and_active_are_three_different_things():
    from datetime import timedelta

    moment = now()
    # Collapsing the first two into "inactive" would hide the only one anybody
    # acted on.
    assert service.state(_Session(revoked_at=moment)) == "REVOKED"
    assert service.state(_Session(expires_at=moment - timedelta(hours=1))) == "EXPIRED"
    assert service.state(_Session(expires_at=moment + timedelta(hours=1))) == "ACTIVE"
    assert service.state(_Session()) == "ACTIVE"


def test_a_revoked_session_is_revoked_whatever_its_expiry_says():
    from datetime import timedelta

    # Somebody's decision outranks the clock: a session signed out an hour ago
    # is not "expired" merely because its token also ran out.
    row = _Session(revoked_at=now(), expires_at=now() - timedelta(hours=2))
    assert service.state(row) == "REVOKED"


def test_the_session_making_the_request_is_recorded(client, monkeypatch):
    headers, sid = _authenticate(monkeypatch)
    listing = _sessions(client, headers)

    # Without this the page lists the seeded sessions and never the one the
    # reader is looking at it from, which is the first row anybody looks for.
    assert listing["current_known"] is True
    current = [item for item in listing["items"] if item["current"]]
    assert len(current) == 1, "exactly one session is the one making this request"
    assert current[0]["state"] == "ACTIVE"

    from src.models.identity import UserSession

    with session_scope() as session:
        row = session.scalar(select(UserSession).where(UserSession.token_id == sid))
        assert row is not None, "the request did not record its session"
        assert row.last_seen_at is not None


def test_only_one_session_is_ever_the_current_one(client, monkeypatch):
    from src.models.identity import UserSession

    # Two sign-ins from the same account, one after the other.
    first_headers, first_sid = _authenticate(monkeypatch)
    _sessions(client, first_headers)
    second_headers, second_sid = _authenticate(monkeypatch)
    listing = _sessions(client, second_headers)

    assert [item["current"] for item in listing["items"]].count(True) == 1
    # And the stored flag agrees, because the administrator's user drawer has
    # no request to derive it from.
    with session_scope() as session:
        rows = {
            row.token_id: row.is_current
            for row in session.scalars(
                select(UserSession).where(UserSession.token_id.in_((first_sid, second_sid)))
            )
        }
    assert rows[second_sid] is True
    assert rows[first_sid] is False


def test_the_current_session_is_derived_from_the_request_not_the_column(client, monkeypatch):
    from src.models.identity import UserSession

    headers, sid = _authenticate(monkeypatch)
    _sessions(client, headers)

    # The column lied — which is exactly what the seed did to every user.
    with session_scope() as session:
        for row in session.scalars(
            select(UserSession).where(UserSession.token_id == sid)
        ):
            row.is_current = False

    listing = _sessions(client, headers)
    current = [item for item in listing["items"] if item["current"]]
    # Still right, because `principal.session_id` is the authority for which
    # session *this request* came from.
    assert len(current) == 1


def test_the_last_seen_time_is_not_written_on_every_request(client, monkeypatch):
    from src.models.identity import UserSession

    headers, sid = _authenticate(monkeypatch)
    _sessions(client, headers)

    with session_scope() as session:
        first = session.scalar(
            select(UserSession.last_seen_at).where(UserSession.token_id == sid)
        )

    _sessions(client, headers)
    with session_scope() as session:
        second = session.scalar(
            select(UserSession.last_seen_at).where(UserSession.token_id == sid)
        )

    # A page making eight calls would otherwise be eight updates to one row
    # for one meaningful event. A minute is finer than any question this page
    # asks (see `SESSION_TOUCH_SECONDS`).
    assert first == second
