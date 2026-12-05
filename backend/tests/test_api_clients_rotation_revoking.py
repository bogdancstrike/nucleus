"""API clients and their credentials (§25): machines that call the platform: api clients rotation revoking."""

from __future__ import annotations

import uuid
from datetime import timedelta

from src.core import vocabulary
from src.core.utils.clock import now
from src.core.data.db import session_scope
from src.services.platform import api_clients as service
from tests.api_clients_support import (  # noqa: F401
    CLIENTS,
    CREDENTIALS,
    _authenticate,
    _make,
    pytestmark,
)


def test_revoking_keeps_the_row_and_records_who(client, monkeypatch):
    """The question after a leak is always when and by whom, and a row that
    vanished answers neither."""
    headers = _authenticate(monkeypatch)
    made = _make(client, headers, name="Leaked")

    answer = client.delete(f"{CREDENTIALS}/{made['credential']['id']}", headers=headers)
    assert answer.status_code == 200
    assert answer.get_json()["state"] == "REVOKED"
    assert answer.get_json()["revoked_at"] is not None

    from src.models.platform import ApiCredential

    with session_scope() as session:
        row = session.get(ApiCredential, uuid.UUID(made["credential"]["id"]))
        assert row is not None
        assert row.revoked_by_id is not None


def test_revoking_twice_is_refused(client, monkeypatch):
    """"Revoke" succeeding twice suggests the first one did not take."""
    headers = _authenticate(monkeypatch)
    made = _make(client, headers, name="Twice revoked")
    client.delete(f"{CREDENTIALS}/{made['credential']['id']}", headers=headers)

    answer = client.delete(f"{CREDENTIALS}/{made['credential']['id']}", headers=headers)
    assert answer.status_code == 409
    assert "already revoked" in answer.get_json()["message"]


def test_a_credentials_state_comes_from_its_dates():
    """`status` is a stored word and the dates are the facts: a key whose
    `expires_at` passed last Tuesday is expired whatever the column says."""

    class _Row:
        def __init__(self, revoked=None, expires=None):
            self.revoked_at = revoked
            self.expires_at = expires

    assert service.credential_state(_Row()) == "ACTIVE"
    assert service.credential_state(_Row(expires=now() + timedelta(days=1))) == "ACTIVE"
    assert service.credential_state(_Row(expires=now() - timedelta(days=1))) == "EXPIRED"
    assert service.credential_state(_Row(revoked=now())) == "REVOKED"
    # Revoked wins: a key revoked before it expired is revoked, not expired.
    assert (
        service.credential_state(_Row(revoked=now(), expires=now() - timedelta(days=9)))
        == "REVOKED"
    )
    assert set(vocabulary.API_CREDENTIAL_STATE) == {"ACTIVE", "EXPIRED", "REVOKED"}


def test_an_expired_credential_is_not_counted_as_live(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    made = _make(client, headers, name="Expiring")

    from src.models.platform import ApiCredential

    with session_scope() as session:
        row = session.get(ApiCredential, uuid.UUID(made["credential"]["id"]))
        row.expires_at = now() - timedelta(minutes=1)

    detail = client.get(f"{CLIENTS}/{made['id']}", headers=headers).get_json()
    assert detail["credential_count"] == 1
    assert detail["live_credentials"] == 0
    assert detail["credentials"][0]["state"] == "EXPIRED"
