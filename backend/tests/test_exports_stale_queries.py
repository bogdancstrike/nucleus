"""Exports that exist as things rather than as responses (§30): exports stale queries."""

from __future__ import annotations

from src.core.data.db import session_scope
from tests.exports_support import (  # noqa: F401
    EXPORTS,
    _authenticate,
    _discard,
    _queue,
    pytestmark,
)


def test_an_export_whose_query_has_gone_stale_still_reads_as_a_record(client, monkeypatch):
    from src.models.platform import BackgroundJob

    headers = _authenticate(monkeypatch)
    body = _queue(client, headers).get_json()

    try:
        with session_scope() as session:
            row = session.get(BackgroundJob, body["id"])
            row.payload = {**(row.payload or {}), "columns": ["gone_away"]}

        # The row is still the record of what somebody asked for, so reading it
        # must not fail — it says the query cannot be read any more.
        again = client.get(f"{EXPORTS}/{body['id']}", headers=headers).get_json()
        assert "no longer exist" in again["description"]
    finally:
        _discard(client, headers, body["id"])


def test_the_reference_continues_from_the_highest_one(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    first = _queue(client, headers).get_json()
    second = _queue(client, headers).get_json()

    try:
        assert first["reference"] != second["reference"]
        assert int(second["reference"].removeprefix("EXP-")) == (
            int(first["reference"].removeprefix("EXP-")) + 1
        )
    finally:
        _discard(client, headers, first["id"])
        _discard(client, headers, second["id"])
