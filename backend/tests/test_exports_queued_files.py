"""Exports that exist as things rather than as responses (§30): exports queued files."""

from __future__ import annotations

import csv
import io

import pytest

from src.core.files import export as writer
from src.core.data.db import session_scope
from tests.exports_support import (  # noqa: F401
    EXPORTS,
    PREFIX,
    RESOURCE,
    _artifact,
    _authenticate,
    _discard,
    _queue,
    pytestmark,
)
from tests.patching import patch_package


def test_the_streaming_ceiling_the_estimate_reports_is_the_one_that_is_enforced(
    client, monkeypatch
):
    # The number a page prints and the number the API refuses at have to be the
    # same number, or the page is lying about the product's own limits.
    patch_package(monkeypatch, writer, "MAX_ROWS", 3)
    headers = _authenticate(monkeypatch)
    body = client.post(
        f"{EXPORTS}/estimate", json={"resource_type": RESOURCE, "format": "csv"}, headers=headers
    ).get_json()

    assert body["can_stream"] is False
    refused = client.post(
        f"{PREFIX}/api/explorer/export",
        json={"resource_type": RESOURCE, "format": "csv"},
        headers=headers,
    )
    assert refused.status_code == 400
    details = refused.get_json()["details"]
    assert details["maximum"] == 3
    # And the refusal points at the path that now exists.
    assert details["queue_instead"] is True


def test_a_queued_export_produces_a_real_file_with_a_real_row_count(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    response = _queue(client, headers)
    assert response.status_code == 201
    body = response.get_json()

    try:
        assert body["reference"].startswith("EXP-")
        assert body["status"] == "SUCCEEDED"
        assert body["rows"] > 0
        assert body["downloadable"] is True

        key, blob = _artifact(body["id"])
        assert key.startswith("exports/")
        # The count on the row is the count in the file. Not "about right":
        # equal, because one was derived from the other.
        lines = list(csv.reader(io.StringIO(blob.decode("utf-8-sig"))))
        assert len(lines) == body["rows"] + 1
        assert body["size_bytes"] == len(blob)
    finally:
        _discard(client, headers, body["id"])


def test_a_queued_export_is_the_same_question_as_the_download_would_have_been(
    client, monkeypatch
):
    # The claim the shared `explorer.Plan` exists for. An export that queued
    # *because* it was large must not be a wider query than the one on screen.
    headers = _authenticate(monkeypatch)
    response = _queue(
        client, headers, filters={"status": "OPEN"}, columns=["reference", "status"]
    )
    body = response.get_json()

    try:
        key, blob = _artifact(body["id"])
        rows = list(csv.DictReader(io.StringIO(blob.decode("utf-8-sig"))))
        assert rows, "the filtered export is empty, so it proves nothing"
        assert {row["Status"] for row in rows} == {"OPEN"}
        # And the columns are the ones asked for, in that order.
        assert list(rows[0]) == ["Reference", "Status"]
    finally:
        _discard(client, headers, body["id"])


def test_the_row_count_matches_what_the_same_statement_counts(client, monkeypatch):
    from src.core.data.query import count_of
    from src.services.records import explorer

    headers = _authenticate(monkeypatch)
    response = _queue(client, headers, filters={"status": "OPEN"})
    body = response.get_json()

    try:
        with session_scope() as session:
            plan = explorer.replan(
                {"resource_type": RESOURCE, "format": "csv", "filters": {"status": "OPEN"}}
            )
            counted = count_of(session, explorer.statement_of(plan))
        assert body["rows"] == counted
    finally:
        _discard(client, headers, body["id"])


def test_the_stored_plan_describes_itself_from_the_field_catalogue(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    response = _queue(client, headers, filters={"status": "OPEN"})
    body = response.get_json()

    try:
        # Re-derived on every read rather than saved as a sentence, so
        # relabelling a field cannot leave a stale description behind.
        assert "Tickets" in body["description"] or "ticket" in body["description"].lower()
        assert body["columns"], "the plan recorded no columns"
    finally:
        _discard(client, headers, body["id"])


def test_a_plan_naming_a_column_that_no_longer_exists_is_a_bad_request():
    from src.core.http.errors import ValidationError
    from src.services.records import explorer

    # Re-validated when it runs rather than trusted: a field can be removed
    # from a resource between queueing an export and producing it, and that has
    # to be a 400 and not a 500 inside a background job.
    with pytest.raises(ValidationError):
        explorer.replan({"resource_type": RESOURCE, "columns": ["a_field_nobody_declared"]})
