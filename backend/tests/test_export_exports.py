"""Exports (§30): export exports."""

from __future__ import annotations

import csv
import io
import json

import pytest

from tests.export_support import PREFIX, _authenticate  # noqa: F401


@pytest.mark.database
def test_the_explorer_exports_the_question_rather_than_the_page(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    question = {
        "resource_type": "task",
        "filters": {"status": "DONE"},
        "columns": ["reference", "title", "status"],
        # A page size the file must ignore: this is the whole point.
        "page_size": 5,
    }

    counted = client.post(
        f"{PREFIX}/api/explorer/query", headers=headers, json=question
    ).get_json()

    response = client.post(
        f"{PREFIX}/api/explorer/export", headers=headers, json={**question, "format": "csv"}
    )

    assert response.status_code == 200
    assert response.mimetype == "text/csv"
    assert "attachment; filename=" in response.headers["Content-Disposition"]

    body = response.get_data(as_text=True).lstrip("﻿")
    rows = list(csv.reader(io.StringIO(body)))
    assert rows[0] == ["Reference", "Title", "Status"]
    # Every matching row, not the five on the page.
    assert len(rows) - 1 == counted["total"]
    assert counted["total"] > 5
    assert {row[2] for row in rows[1:]} == {"DONE"}


@pytest.mark.database
def test_the_explorer_export_honours_the_requested_format(client, monkeypatch):
    from openpyxl import load_workbook

    headers = _authenticate(monkeypatch)
    question = {
        "resource_type": "task",
        "filters": {"status": "DONE"},
        "columns": ["reference", "title"],
    }

    as_json = client.post(
        f"{PREFIX}/api/explorer/export", headers=headers, json={**question, "format": "json"}
    )
    as_xlsx = client.post(
        f"{PREFIX}/api/explorer/export", headers=headers, json={**question, "format": "xlsx"}
    )

    parsed = json.loads(as_json.get_data(as_text=True))
    assert isinstance(parsed, list) and parsed
    assert set(parsed[0]) == {"reference", "title"}

    assert as_xlsx.mimetype == (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    sheet = load_workbook(io.BytesIO(as_xlsx.get_data())).active
    assert [cell.value for cell in sheet[1]] == ["Reference", "Title"]


@pytest.mark.database
def test_an_unknown_export_column_is_refused_before_anything_is_written(client, monkeypatch):
    response = client.post(
        f"{PREFIX}/api/explorer/export", headers=_authenticate(monkeypatch),
        json={"resource_type": "task", "columns": ["reference", "salary"]},
    )

    assert response.status_code == 400
    assert response.get_json()["details"]["columns"] == ["salary"]


@pytest.mark.database
def test_the_audit_ledger_exports_under_the_filters_on_screen(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    query = "action=UPDATE&result=SUCCESS"

    listed = client.get(f"{PREFIX}/admin/audit?{query}&page_size=1", headers=headers).get_json()
    response = client.get(f"{PREFIX}/admin/audit/export?{query}&format=csv", headers=headers)

    assert response.status_code == 200
    assert "audit-log-" in response.headers["Content-Disposition"]

    rows = list(csv.reader(io.StringIO(response.get_data(as_text=True).lstrip("﻿"))))
    assert len(rows) - 1 == listed["total"]
    assert "Correlation ID" in rows[0]
    # The columns a table has no room for but an investigation needs.
    assert "Impersonator" in rows[0]


@pytest.mark.database
def test_the_audit_export_needs_both_reading_and_exporting(client, monkeypatch):
    # ANALYST reads the ledger and may export; OPERATOR may export records but
    # cannot read the ledger at all.
    analyst = client.get(
        f"{PREFIX}/admin/audit/export?format=csv&page_size=1",
        headers=_authenticate(monkeypatch, "analyst", "analyst"),
    )
    operator = client.get(
        f"{PREFIX}/admin/audit/export?format=csv",
        headers=_authenticate(monkeypatch, "operator", "operator"),
    )

    assert analyst.status_code == 200
    assert operator.status_code == 403
    assert operator.get_json()["details"]["missing"] == ["audit.view"]
