"""Loading a spreadsheet somebody exported from something else (§29): imports error records."""

from __future__ import annotations

from sqlalchemy import select

from src.core.data.db import session_scope
from src.services.transfer import imports as service
from tests.imports_support import (  # noqa: F401
    IMPORTS,
    _authenticate,
    _begin,
    _csv,
    _discard,
    _execute,
    _rows,
    pytestmark,
)
from tests.patching import patch_package


def test_the_first_press_drops_the_staged_file_and_keeps_the_record(client, monkeypatch):
    from src.models.platform import ImportRun

    headers = _authenticate(monkeypatch)
    body = _begin(client, headers, _csv(_rows(2))).get_json()

    answer = client.delete(f"{IMPORTS}/{body['id']}", headers=headers)
    assert answer.status_code == 200
    assert answer.get_json()["status"] == "CANCELLED"
    assert answer.get_json()["removed"] is False

    with session_scope() as session:
        row = session.get(ImportRun, body["id"])
        assert row is not None, "the record of the attempt survives the first press"
        # The copy of somebody's spreadsheet does not — that is the part that
        # may need to be gone now.
        assert row.staged_rows is None
        assert row.total_rows == 2

    _discard(client, headers, body["id"])


def test_the_second_press_removes_the_record(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    body = _begin(client, headers, _csv(_rows(1))).get_json()

    assert client.delete(f"{IMPORTS}/{body['id']}", headers=headers).get_json()[
        "removed"
    ] is False
    second = client.delete(f"{IMPORTS}/{body['id']}", headers=headers)
    assert second.status_code == 200
    assert second.get_json()["removed"] is True
    assert client.get(f"{IMPORTS}/{body['id']}", headers=headers).status_code == 404


def test_the_removed_record_leaves_its_history_behind(client, monkeypatch):
    from src.models.platform import AuditLog

    headers = _authenticate(monkeypatch)
    body = _begin(client, headers, _csv(_rows(1))).get_json()
    _discard(client, headers, body["id"])

    with session_scope() as session:
        actions = set(
            session.scalars(
                select(AuditLog.action).where(AuditLog.resource_id == body["id"])
            ).all()
        )
    # The reason removing the row is defensible: the history is in the one
    # place the person who made the run cannot edit it.
    assert {"import.begin", "import.discard", "import.remove"} <= actions


def test_a_completed_import_can_be_removed_but_not_re_run(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    body = _begin(client, headers, _csv(_rows(1))).get_json()
    client.put(
        f"{IMPORTS}/{body['id']}/mapping",
        json={"column_mapping": {"name": "name", "email": "email", "segment": "segment"}},
        headers=headers,
    )
    _execute(client, headers, body["id"])

    # Its file is already gone, so the one press left removes the record —
    # there is nothing else to take away.
    answer = client.delete(f"{IMPORTS}/{body['id']}", headers=headers)
    assert answer.status_code == 200
    assert answer.get_json()["removed"] is True
    assert client.post(f"{IMPORTS}/{body['id']}/execute", headers=headers).status_code == 404


def test_a_running_import_cannot_be_discarded(client, monkeypatch):
    from src.models.platform import ImportRun

    headers = _authenticate(monkeypatch)
    body = _begin(client, headers, _csv(_rows(1))).get_json()

    try:
        with session_scope() as session:
            session.get(ImportRun, body["id"]).status = "RUNNING"
        answer = client.delete(f"{IMPORTS}/{body['id']}", headers=headers)
        # Not while it is writing: removing the row mid-transaction would lose
        # the only record of what is happening.
        assert answer.status_code == 409
    finally:
        with session_scope() as session:
            row = session.get(ImportRun, body["id"])
            if row is not None:
                row.status = "DRAFT"
        _discard(client, headers, body["id"])


def test_only_so_many_may_be_open_at_once(client, monkeypatch):
    patch_package(monkeypatch, service, "MAX_OPEN_PER_PERSON", 1)
    headers = _authenticate(monkeypatch)
    first = _begin(client, headers, _csv(_rows(1))).get_json()

    try:
        refused = _begin(client, headers, _csv(_rows(1)))
        assert refused.status_code == 409
        # A draft holds a whole file, so the limit is about held data as much
        # as about rows of a table.
        assert refused.get_json()["details"]["maximum"] == 1
    finally:
        _discard(client, headers, first["id"])
