"""Loading a spreadsheet somebody exported from something else (§29). — the error report — imports error report."""

from __future__ import annotations

import csv
import io

from tests.imports_support import (  # noqa: F401
    ENUM_BAD,
    ENUM_FIELD,
    IMPORTS,
    TARGET,
    _authenticate,
    _begin,
    _csv,
    _discard,
    _rows,
    pytestmark,
)


def test_the_problems_come_back_as_a_file_to_fix_in_the_spreadsheet(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    rows = [*_rows(1), {"name": "Import Test Bad", "email": "x@example.test", "segment": ENUM_BAD}]
    body = _begin(client, headers, _csv(rows)).get_json()

    try:
        client.put(
            f"{IMPORTS}/{body['id']}/mapping",
            json={"column_mapping": {"name": "name", "email": "email", "segment": "segment"}},
            headers=headers,
        )
        answer = client.get(f"{IMPORTS}/{body['id']}/problems", headers=headers)
        assert answer.status_code == 200
        assert "text/csv" in answer.headers["Content-Type"]

        lines = list(csv.DictReader(io.StringIO(answer.get_data(as_text=True).lstrip("﻿"))))
        # The four things needed to find and fix one.
        assert set(lines[0]) == {"Line", "Column", "Value", "Problem"}
        assert lines[0]["Line"] == "3"
        assert lines[0]["Column"] == ENUM_FIELD
        assert lines[0]["Value"] == ENUM_BAD
    finally:
        _discard(client, headers, body["id"])


def test_an_import_with_nothing_wrong_has_no_report(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    body = _begin(client, headers, _csv(_rows(1))).get_json()

    try:
        client.put(
            f"{IMPORTS}/{body['id']}/mapping",
            json={"column_mapping": {"name": "name", "email": "email", "segment": "segment"}},
            headers=headers,
        )
        # 404 rather than an empty file: a downloaded CSV with a header and no
        # rows reads as "the report is broken".
        assert client.get(f"{IMPORTS}/{body['id']}/problems", headers=headers).status_code == 404
    finally:
        _discard(client, headers, body["id"])


def test_the_listing_is_mine_and_only_mine(client, monkeypatch):
    headers = _authenticate(monkeypatch, "manager", "manager")
    body = _begin(client, headers, _csv(_rows(1))).get_json()

    try:
        mine = client.get(IMPORTS, headers=headers).get_json()
        assert body["id"] in [row["id"] for row in mine["items"]]

        admin = _authenticate(monkeypatch, "admin", "administrator")
        theirs = client.get(IMPORTS, headers=admin).get_json()
        assert body["id"] not in [row["id"] for row in theirs["items"]]
    finally:
        headers = _authenticate(monkeypatch, "manager", "manager")
        _discard(client, headers, body["id"])


def test_an_administrator_cannot_read_somebody_elses_staged_file(client, monkeypatch):
    headers = _authenticate(monkeypatch, "manager", "manager")
    body = _begin(client, headers, _csv(_rows(1))).get_json()

    try:
        admin = _authenticate(monkeypatch, "admin", "administrator")
        # A staged import holds the contents of a spreadsheet — names, emails,
        # whatever it had. 404 rather than 403, for the reason an export's
        # artefact is: the reply must not confirm the reference exists.
        assert client.get(f"{IMPORTS}/{body['id']}", headers=admin).status_code == 404
        assert client.post(f"{IMPORTS}/{body['id']}/execute", headers=admin).status_code == 404
    finally:
        headers = _authenticate(monkeypatch, "manager", "manager")
        _discard(client, headers, body["id"])


def test_a_role_without_the_import_privilege_is_refused(client, monkeypatch):
    # Narrower than `records.create` on purpose: creating one record is a form
    # somebody can see, importing five thousand is not.
    headers = _authenticate(monkeypatch, "operator", "operator")
    assert client.get(IMPORTS, headers=headers).status_code == 403
    assert client.get(f"{IMPORTS}/catalogue", headers=headers).status_code == 403
    assert _begin(client, headers, _csv(_rows(1))).status_code == 403


def test_only_datasets_that_can_be_created_are_offered(client, monkeypatch):
    from src.services.records import explorer

    headers = _authenticate(monkeypatch)
    catalogue = client.get(f"{IMPORTS}/catalogue", headers=headers).get_json()
    offered = {item["key"] for item in catalogue["targets"]}

    assert TARGET in offered
    for key, resource in explorer.resources().items():
        if resource.identity is None:
            # A picker offering a dataset whose create 400s wastes somebody's
            # time (§76).
            assert key not in offered


def test_a_dataset_that_cannot_be_created_is_refused(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    answer = _begin(client, headers, _csv(_rows(1)), target_entity="nothing-like-this")
    assert answer.status_code == 400
    assert "available" in answer.get_json()["details"]
