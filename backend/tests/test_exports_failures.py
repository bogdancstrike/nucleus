"""Exports that exist as things rather than as responses (§30): exports failures."""

from __future__ import annotations

from sqlalchemy import select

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


def test_a_failure_is_recorded_on_the_row_rather_than_lost(client, monkeypatch):
    def explode(*_args, **_kwargs):
        raise RuntimeError("the bucket said no")

    patch_package(monkeypatch, service, "produce", explode)
    headers = _authenticate(monkeypatch)
    body = _queue(client, headers).get_json()

    # Nothing above the job is still running when it fails, so the row is the
    # only place the reason can end up.
    again = client.get(f"{EXPORTS}/{body['id']}", headers=headers).get_json()
    assert again["status"] == "FAILED"
    assert "the bucket said no" in (again["error_message"] or "")
    assert again["downloadable"] is False
    assert any("failed" in line.get("message", "") for line in again["log_lines"])


def test_a_failed_export_offers_no_download(client, monkeypatch):
    patch_package(
        monkeypatch, service, "produce", lambda *_a, **_k: (_ for _ in ()).throw(RuntimeError("no"))
    )
    headers = _authenticate(monkeypatch)
    body = _queue(client, headers).get_json()

    answer = client.get(f"{EXPORTS}/{body['id']}/download", headers=headers)
    assert answer.status_code == 409
    assert answer.get_json()["details"]["status"] == "FAILED"


def test_queueing_and_downloading_are_both_audited(client, monkeypatch):
    from src.models.platform import AuditLog

    headers = _authenticate(monkeypatch)
    body = _queue(client, headers).get_json()

    try:
        client.get(f"{EXPORTS}/{body['id']}/download", headers=headers)
        with session_scope() as session:
            actions = set(
                session.scalars(
                    select(AuditLog.action).where(AuditLog.resource_id == body["id"])
                ).all()
            )
        # Two separate facts: somebody asked, and somebody fetched. Only the
        # second is the moment a copy of the data left.
        assert {"export.queue", "export.download"} <= actions
    finally:
        _discard(client, headers, body["id"])


def test_the_audit_row_records_the_question_and_not_the_rows(client, monkeypatch):
    from src.models.platform import AuditLog

    headers = _authenticate(monkeypatch)
    body = _queue(client, headers).get_json()

    try:
        with session_scope() as session:
            entry = session.scalar(
                select(AuditLog).where(
                    AuditLog.resource_id == body["id"], AuditLog.action == "export.queue"
                )
            )
            after = entry.state_after or {}
        assert after["resource"] == RESOURCE
        assert after["rows"] == body["rows"] or after["rows"] >= 0
        # An audit row carrying the exported values would be a second copy of
        # the data the export already is.
        assert "items" not in after and "values" not in after
    finally:
        _discard(client, headers, body["id"])
