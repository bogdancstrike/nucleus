"""Exports that exist as things rather than as responses (§30). — the ceilings — exports ceilings."""

from __future__ import annotations

from sqlalchemy import select

from src.core.files import export as writer
from src.core.utils.clock import now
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


def test_above_the_installations_ceiling_it_is_refused_with_the_number(client, monkeypatch):
    patch_package(monkeypatch, service, "DEFAULT_MAX_ROWS", 2)
    patch_package(monkeypatch, service, "max_rows", lambda _session: 2)
    headers = _authenticate(monkeypatch)

    refused = client.post(EXPORTS, json={"resource_type": RESOURCE}, headers=headers)
    assert refused.status_code == 400
    details = refused.get_json()["details"]
    assert details["maximum"] == 2
    # Named, so an administrator knows which row to edit rather than being told
    # to "narrow the query" with no other option.
    assert details["setting"] == "limits.max_export_rows"


def test_the_ceiling_comes_from_the_settings_table(client, monkeypatch):
    from src.models.platform import SystemSetting

    headers = _authenticate(monkeypatch)
    with session_scope() as session:
        row = session.scalar(
            select(SystemSetting).where(SystemSetting.key == "limits.max_export_rows")
        )
        assert row is not None, "run `make seed-settings`; the setting is not there"
        stored = (row.value or {}).get("value")

    body = client.get(f"{EXPORTS}/catalogue", headers=headers).get_json()
    assert body["max_rows"] == stored


def test_the_spreadsheet_ceiling_is_not_raised_by_the_setting(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    body = client.get(f"{EXPORTS}/catalogue", headers=headers).get_json()
    formats = {entry["key"]: entry for entry in body["formats"]}

    # A zip container has to be finished before it can be sent, which is a
    # property of the format and not of the installation.
    assert formats["xlsx"]["maximum"] <= writer.MAX_XLSX_ROWS
    assert formats["csv"]["maximum"] == body["max_rows"]


def test_a_pending_export_that_is_too_old_reads_as_stalled(client, monkeypatch):
    from datetime import timedelta

    from src.models.platform import BackgroundJob

    headers = _authenticate(monkeypatch)
    body = _queue(client, headers).get_json()

    try:
        with session_scope() as session:
            row = session.get(BackgroundJob, body["id"])
            row.status = "QUEUED"
            row.started_at = None
            # Backdated, and put back in the `finally`: the conftest sweep
            # decides what a test created by comparing `created_at` against
            # the instant the test began, so a row moved into the past is a row
            # that leaks into the demo database. Two of them did.
            row.created_at = row.created_at - timedelta(hours=3)
            assert service.stalled(row) is True

        # `core/runtime/background` loses in-flight work when the process restarts, so
        # a QUEUED row nothing will ever pick up is a state this platform
        # genuinely produces. A spinner that never stops is the wrong answer.
        again = client.get(f"{EXPORTS}/{body['id']}", headers=headers).get_json()
        assert again["stalled"] is True
        assert again["downloadable"] is False
    finally:
        with session_scope() as session:
            row = session.get(BackgroundJob, body["id"])
            if row is not None:
                row.status = "SUCCEEDED"
                row.created_at = now()
        _discard(client, headers, body["id"])


def test_a_stalled_export_does_not_hold_a_slot_forever(client, monkeypatch):
    from datetime import timedelta

    from src.models.platform import BackgroundJob

    patch_package(monkeypatch, service, "MAX_PENDING_PER_PERSON", 1)
    headers = _authenticate(monkeypatch)
    first = _queue(client, headers).get_json()

    try:
        with session_scope() as session:
            row = session.get(BackgroundJob, first["id"])
            row.status = "QUEUED"
            row.started_at = None
            # Put back in the `finally` — see the note in the test above.
            row.created_at = row.created_at - timedelta(hours=3)

        # Three of these and a limit of three would mean the button never
        # worked again, which is what the seeded queue's pending exports would
        # otherwise do on a fresh installation.
        second = _queue(client, headers)
        assert second.status_code == 201, second.get_json()
        _discard(client, headers, second.get_json()["id"])
    finally:
        with session_scope() as session:
            row = session.get(BackgroundJob, first["id"])
            if row is not None:
                row.status = "SUCCEEDED"
                row.created_at = now()
        _discard(client, headers, first["id"])
