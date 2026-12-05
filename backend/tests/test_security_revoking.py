"""The reader's own security page (§41): sessions, sign-ins, and enforcement: security revoking."""

from __future__ import annotations

from sqlalchemy import select

from src.core.utils.clock import now
from src.core.data.db import session_scope
from tests.security_support import (  # noqa: F401
    PREFIX,
    SECURITY,
    _authenticate,
    _row,
    _sessions,
    _tokens,
    pytestmark,
)


def test_revoking_a_session_refuses_its_next_request(client, monkeypatch):
    """The claim the whole page rests on.

    Before this, nothing read `user_sessions` — so the button would have
    reported success and the device would have carried on working.
    """
    headers, _sid = _authenticate(monkeypatch)
    mine = _row(client, headers)

    answer = client.delete(f"{SECURITY}/sessions/{mine['id']}", headers=headers)
    assert answer.status_code == 200
    assert answer.get_json()["state"] == "REVOKED"

    # The *same* token, which is still cryptographically valid: what makes it
    # unacceptable is the row, which is the design the model claimed all along.
    after = client.get(f"{SECURITY}/sessions", headers=headers)
    assert after.status_code == 401
    assert "signed out" in after.get_json()["message"]


def test_a_revoked_session_cannot_reach_anything_at_all(client, monkeypatch):
    # Refused before a permission is consulted, so it is not a 403 about a
    # missing privilege but a 401 about an unacceptable credential.
    headers, _sid = _authenticate(monkeypatch, "manager", "manager")
    mine = _row(client, headers)
    client.delete(f"{SECURITY}/sessions/{mine['id']}", headers=headers)

    for url in (f"{PREFIX}/api/me", f"{PREFIX}/notifications", f"{SECURITY}/overview"):
        assert client.get(url, headers=headers).status_code == 401, url


def test_revoking_the_same_session_twice_says_so(client, monkeypatch):
    headers, _sid = _authenticate(monkeypatch)
    mine = _row(client, headers)
    client.delete(f"{SECURITY}/sessions/{mine['id']}", headers=headers)

    # A new sign-in, because the old one is refused now.
    headers, _sid = _authenticate(monkeypatch)
    again = client.delete(f"{SECURITY}/sessions/{mine['id']}", headers=headers)
    assert again.status_code == 409
    assert again.get_json()["details"]["state"] == "REVOKED"


def test_signing_out_everywhere_else_keeps_this_session(client, monkeypatch):
    from src.models.identity import UserSession

    # An older sign-in, then the one that sweeps.
    old_headers, old_sid = _authenticate(monkeypatch)
    _sessions(client, old_headers)
    headers, sid = _authenticate(monkeypatch)
    _sessions(client, headers)

    answer = client.post(f"{SECURITY}/sessions/revoke-others", headers=headers)
    assert answer.status_code == 200
    body = answer.get_json()
    assert body["revoked"] >= 1

    # This one still works — an operation that signed you out too would make
    # its own result impossible to look at.
    assert client.get(f"{SECURITY}/sessions", headers=headers).status_code == 200
    # And the other one does not.
    assert client.get(f"{SECURITY}/sessions", headers=old_headers).status_code == 401

    with session_scope() as session:
        kept = session.scalar(select(UserSession).where(UserSession.token_id == sid))
        gone = session.scalar(select(UserSession).where(UserSession.token_id == old_sid))
    assert kept.revoked_at is None
    assert gone.revoked_at is not None


def test_signing_out_everywhere_else_with_nowhere_else_is_not_an_error(client, monkeypatch):
    headers, _sid = _authenticate(monkeypatch, "user", "viewer")
    # Whatever the seed left this persona, sweeping twice must be safe: the
    # second call has nothing to do and should say so rather than fail.
    assert client.post(f"{SECURITY}/sessions/revoke-others", headers=headers).status_code == 200
    second = client.post(f"{SECURITY}/sessions/revoke-others", headers=headers)
    assert second.status_code == 200
    assert second.get_json()["revoked"] == 0


def test_an_expired_session_offers_nothing_to_revoke(client, monkeypatch):
    from datetime import timedelta

    from src.models.identity import UserSession

    headers, sid = _authenticate(monkeypatch)
    _sessions(client, headers)

    with session_scope() as session:
        row = session.scalar(select(UserSession).where(UserSession.token_id == sid))
        row.expires_at = now() - timedelta(hours=1)
        expired_id = str(row.id)

    listing = _sessions(client, headers)
    found = next(item for item in listing["items"] if item["id"] == expired_id)
    assert found["state"] == "EXPIRED"
    # Nothing to act on: revoking something time has already ended is a
    # button that changes nothing (§76).
    assert found["can_revoke"] is False
    assert client.delete(f"{SECURITY}/sessions/{expired_id}", headers=headers).status_code == 409
