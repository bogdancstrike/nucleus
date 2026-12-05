"""Exports (§30): export csv."""

from __future__ import annotations

import csv
import io
import json

import pytest

from src.core.files import export
from tests.export_support import COLUMNS, PREFIX, _authenticate  # noqa: F401


def test_csv_starts_with_a_bom_so_excel_reads_utf8():
    # Without it, Excel on Windows reads the file as the local codepage and
    # every accented name in it comes out mangled.
    body = "".join(export.csv_lines([{"reference": "TSK-1", "title": "Café résumé"}], COLUMNS))

    assert body.startswith("﻿")
    assert "Café résumé" in body


def test_csv_quotes_anything_a_spreadsheet_would_execute():
    rows = [
        {"reference": "=cmd|'/c calc'!A1", "title": "+1234"},
        {"reference": "@SUM(1)", "title": "-alarming"},
        {"reference": "ordinary", "title": "also ordinary"},
    ]

    body = "".join(export.csv_lines(rows, COLUMNS))
    parsed = list(csv.reader(io.StringIO(body.lstrip("﻿"))))

    assert parsed[1] == ["'=cmd|'/c calc'!A1", "'+1234"]
    assert parsed[2] == ["'@SUM(1)", "'-alarming"]
    # An ordinary value is left exactly as it was: a quote in front of every
    # cell is its own kind of broken export.
    assert parsed[3] == ["ordinary", "also ordinary"]


def test_csv_leaves_a_negative_number_a_number():
    # `cell` keeps numbers numeric, so `defuse` never sees them and a numeric
    # column does not silently become text.
    body = "".join(export.csv_lines([{"reference": -3, "title": 4.5}], COLUMNS))
    parsed = list(csv.reader(io.StringIO(body.lstrip("﻿"))))

    assert parsed[1] == ["-3", "4.5"]


def test_json_is_a_real_array_and_keeps_null_as_null():
    rows = [{"reference": "TSK-1", "title": None}, {"reference": "TSK-2", "title": "second"}]

    parsed = json.loads("".join(export.json_lines(rows, COLUMNS)))

    assert parsed == [
        {"reference": "TSK-1", "title": None},
        {"reference": "TSK-2", "title": "second"},
    ]


def test_json_of_nothing_is_an_empty_array_not_an_empty_file():
    assert json.loads("".join(export.json_lines([], COLUMNS))) == []


def test_xlsx_is_a_workbook_with_the_declared_headings():
    from openpyxl import load_workbook

    blob = export.xlsx_bytes([{"reference": "TSK-1", "title": "First"}], COLUMNS)
    sheet = load_workbook(io.BytesIO(blob)).active

    assert [cell.value for cell in sheet[1]] == ["Reference", "Title"]
    assert [cell.value for cell in sheet[2]] == ["TSK-1", "First"]


def test_a_filename_says_what_it_holds_and_sorts_by_when():
    name = export.filename("audit log/2026", "csv")

    assert name.startswith("audit-log-2026-")
    assert name.endswith(".csv")


def test_an_unknown_format_is_a_client_error():
    from src.core.http.errors import ValidationError

    with pytest.raises(ValidationError):
        export.parse_format("pdf")
    assert export.parse_format(None) == "csv"
    assert export.parse_format("XLSX") == "xlsx"


def test_xlsx_is_capped_lower_than_the_streaming_formats():
    # It has to be complete before the first byte goes out, so the ceiling is
    # what one worker should hold rather than what a stream can carry.
    assert export.limit_for("xlsx") < export.limit_for("csv")
    assert export.limit_for("json") == export.MAX_ROWS


def test_export_endpoints_require_a_bearer_token(client):
    assert client.get(f"{PREFIX}/admin/audit/export").status_code == 401
    assert client.post(f"{PREFIX}/api/explorer/export", json={}).status_code == 401


@pytest.mark.database
def test_taking_a_copy_away_is_a_separate_permission_from_reading(client, monkeypatch):
    # VIEWER may read records and may not export them. Reading the ledger and
    # walking out of the building with it are different privileges.
    headers = _authenticate(monkeypatch, "user", "viewer")

    refused = client.post(
        f"{PREFIX}/api/explorer/export", headers=headers,
        json={"resource_type": "task", "format": "csv"},
    )

    assert refused.status_code == 403
    assert "records.export" in refused.get_json()["details"]["missing"]
