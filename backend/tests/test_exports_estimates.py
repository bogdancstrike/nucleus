"""Exports that exist as things rather than as responses (§30): exports estimates."""

from __future__ import annotations

from src.core.runtime import background
from src.core.data.db import session_scope
from src.services.transfer import exports as service
from tests.exports_support import (  # noqa: F401
    EXPORTS,
    RESOURCE,
    _authenticate,
    _discard,
    _queue,
    pytestmark,
)
from tests.patching import patch_package


def test_a_fresh_pending_export_does_hold_one(client, monkeypatch):
    from src.models.platform import BackgroundJob

    patch_package(monkeypatch, service, "MAX_PENDING_PER_PERSON", 1)
    headers = _authenticate(monkeypatch)
    first = _queue(client, headers).get_json()

    try:
        with session_scope() as session:
            session.get(BackgroundJob, first["id"]).status = "RUNNING"

        refused = client.post(EXPORTS, json={"resource_type": RESOURCE}, headers=headers)
        assert refused.status_code == 409
        details = refused.get_json()["details"]
        assert details["maximum"] == 1
        # Named, so somebody can go and look at the one that is blocking them
        # rather than being told a number.
        assert first["reference"] in details["references"]
    finally:
        with session_scope() as session:
            row = session.get(BackgroundJob, first["id"])
            if row is not None:
                row.status = "SUCCEEDED"
        _discard(client, headers, first["id"])


def test_asking_again_makes_a_new_export_and_leaves_the_old_one_alone(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    first = _queue(client, headers).get_json()

    with background.synchronous():
        answer = client.post(f"{EXPORTS}/{first['id']}/again", headers=headers)
    assert answer.status_code == 201
    second = answer.get_json()

    try:
        # A new row, not a second attempt at the old one: the rows have moved on
        # since the first was asked for, and a file whose reference says one
        # moment and whose contents say another is worse than no file.
        assert second["id"] != first["id"]
        assert second["reference"] != first["reference"]
        assert second["attempt"] == 1
        # And the original is untouched, artefact included.
        untouched = client.get(f"{EXPORTS}/{first['id']}", headers=headers).get_json()
        assert untouched["downloadable"] is True
        assert untouched["reference"] == first["reference"]
    finally:
        _discard(client, headers, first["id"])
        _discard(client, headers, second["id"])


def test_asking_again_asks_the_same_question(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    first = _queue(
        client, headers, filters={"status": "OPEN"}, columns=["reference", "status"]
    ).get_json()

    with background.synchronous():
        second = client.post(f"{EXPORTS}/{first['id']}/again", headers=headers).get_json()

    try:
        assert second["columns"] == first["columns"]
        assert second["description"] == first["description"]
    finally:
        _discard(client, headers, first["id"])
        _discard(client, headers, second["id"])


def test_asking_again_on_somebody_elses_export_is_not_offered(client, monkeypatch):
    headers = _authenticate(monkeypatch, "analyst", "analyst")
    body = _queue(client, headers).get_json()

    try:
        admin = _authenticate(monkeypatch, "admin", "administrator")
        assert client.post(f"{EXPORTS}/{body['id']}/again", headers=admin).status_code == 404
    finally:
        headers = _authenticate(monkeypatch, "analyst", "analyst")
        _discard(client, headers, body["id"])


def test_asking_again_on_a_stale_question_is_refused_with_the_reason(client, monkeypatch):
    from src.models.platform import BackgroundJob

    headers = _authenticate(monkeypatch)
    body = _queue(client, headers).get_json()

    try:
        with session_scope() as session:
            row = session.get(BackgroundJob, body["id"])
            row.payload = {**(row.payload or {}), "columns": ["gone_away"]}

        # Refused through the ordinary validation rather than accepted and
        # failed inside a background job, which is where it used to be found.
        answer = client.post(f"{EXPORTS}/{body['id']}/again", headers=headers)
        assert answer.status_code == 400
        assert "gone_away" in str(answer.get_json())
    finally:
        _discard(client, headers, body["id"])
