"""API clients and their credentials (§25): machines that call the platform: api clients rotation key."""

from __future__ import annotations

import uuid
from datetime import timedelta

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


def test_rotation_mints_a_new_key_and_keeps_the_old_one_working(client, monkeypatch):
    """A rotation that killed the previous secret the instant a new one was
    minted is an outage with extra steps: every caller holding the old key
    fails until somebody redeploys them."""
    headers = _authenticate(monkeypatch)
    made = _make(client, headers, name="Rotating")
    original = made["credential"]

    answer = client.post(
        f"{CLIENTS}/{made['id']}/rotate",
        headers=headers,
        json={"credential_id": original["id"]},
    )
    assert answer.status_code == 201
    body = answer.get_json()

    assert body["secret"] != made["secret"]
    assert body["secret_shown_once"] is True
    assert body["credential"]["rotated_from_id"] == original["id"]
    # The old one still works, with a deadline.
    assert body["replaced"]["state"] == "ACTIVE"
    assert body["replaced"]["expires_at"] is not None
    assert body["grace_days"] == service.ROTATION_GRACE_DAYS


def test_rotation_never_extends_the_life_of_the_old_key(client, monkeypatch):
    """If it already expires sooner than the grace period, rotating must not
    push that out — otherwise rotating a nearly-dead key revives it."""
    headers = _authenticate(monkeypatch)
    made = _make(client, headers, name="Already dying")

    from src.models.platform import ApiCredential

    soon = now() + timedelta(days=1)
    with session_scope() as session:
        row = session.get(ApiCredential, uuid.UUID(made["credential"]["id"]))
        row.expires_at = soon

    client.post(
        f"{CLIENTS}/{made['id']}/rotate",
        headers=headers,
        json={"credential_id": made["credential"]["id"]},
    )

    with session_scope() as session:
        row = session.get(ApiCredential, uuid.UUID(made["credential"]["id"]))
        assert row.expires_at <= soon


def test_the_rotation_chain_is_recorded(client, monkeypatch):
    """"How old is the key this service is using" is a question with an answer
    only because each rotation points at the one before it."""
    headers = _authenticate(monkeypatch)
    made = _make(client, headers, name="Chained")

    first = made["credential"]["id"]
    second = client.post(
        f"{CLIENTS}/{made['id']}/rotate", headers=headers, json={"credential_id": first}
    ).get_json()["credential"]
    third = client.post(
        f"{CLIENTS}/{made['id']}/rotate",
        headers=headers,
        json={"credential_id": second["id"]},
    ).get_json()["credential"]

    assert second["rotated_from_id"] == first
    assert third["rotated_from_id"] == second["id"]


def test_rotating_a_revoked_credential_is_refused(client, monkeypatch):
    """There is nothing to rotate: it is already dead. Adding a fresh key is
    the thing somebody wants, and saying so is more use than a 500."""
    headers = _authenticate(monkeypatch)
    made = _make(client, headers, name="Revoked then rotated")
    client.delete(f"{CREDENTIALS}/{made['credential']['id']}", headers=headers)

    answer = client.post(
        f"{CLIENTS}/{made['id']}/rotate",
        headers=headers,
        json={"credential_id": made["credential"]["id"]},
    )
    assert answer.status_code == 409
    assert "nothing to rotate" in answer.get_json()["message"]


def test_a_credential_from_another_client_cannot_be_rotated(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    mine = _make(client, headers, name="Mine")
    theirs = _make(client, headers, name="Theirs")

    answer = client.post(
        f"{CLIENTS}/{mine['id']}/rotate",
        headers=headers,
        json={"credential_id": theirs["credential"]["id"]},
    )
    assert answer.status_code == 404
