"""Loading a spreadsheet somebody exported from something else (§29): imports row rules."""

from __future__ import annotations

from src.core.data.db import session_scope
from tests.imports_support import (  # noqa: F401
    ENUM_BAD,
    ENUM_FIELD,
    IMPORTS,
    _authenticate,
    _begin,
    _csv,
    _discard,
    _rows,
    pytestmark,
)


def test_the_counts_add_up(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    rows = [
        {"name": "Import Test Customer 1", "email": "a@example.test",
         "segment": "SMB", "legacy": ""},
        {"name": "Import Test Customer 2", "email": "b@example.test",
         "segment": "SMB", "legacy": ""},
        # Wrong: an enum value the dataset's own vocabulary does not have.
        {"name": "Import Test Bad", "email": "bad@example.test",
         "segment": ENUM_BAD, "legacy": ""},
        # Nothing in any *mapped* column, but not an empty line — a wholly
        # blank line never reaches this step, because `importer.read` drops it
        # as a trailing newline. This is the case "skipped" is actually for:
        # a row carrying only data nobody mapped.
        {"name": "", "email": "", "segment": "", "legacy": "L-9"},
    ]
    body = _begin(client, headers, _csv(rows)).get_json()

    try:
        mapped = client.put(
            f"{IMPORTS}/{body['id']}/mapping",
            json={
                "column_mapping": {
                    "name": "name",
                    "email": "email",
                    "segment": "segment",
                    "legacy": "",
                }
            },
            headers=headers,
        ).get_json()

        # The claim, stated as arithmetic. The seeded runs carried
        # `valid = total - invalid` beside a non-zero `skipped`, which made
        # three of the four numbers mutually impossible.
        assert (
            mapped["valid_rows"] + mapped["invalid_rows"] + mapped["skipped_rows"]
            == mapped["total_rows"]
        )
        assert mapped["skipped_rows"] == 1
    finally:
        _discard(client, headers, body["id"])


def test_a_row_is_refused_by_the_rule_a_form_uses(client, monkeypatch):
    from src.services.records import explorer
    from src.services.records import writes as record_writes

    headers = _authenticate(monkeypatch)
    rows = [{"name": "Import Test Enum", "email": "e@example.test", "segment": ENUM_BAD}]
    body = _begin(client, headers, _csv(rows)).get_json()

    try:
        mapped = client.put(
            f"{IMPORTS}/{body['id']}/mapping",
            json={"column_mapping": {"name": "name", "email": "email", "segment": ENUM_FIELD}},
            headers=headers,
        ).get_json()

        problem = next(item for item in mapped["errors"] if item["field"] == ENUM_FIELD)
        # The *same message* a form would give, because it is the same
        # function. An importer with its own rules would drift from this and
        # nobody would know until an execute failed.
        with session_scope() as session:
            resource = explorer.resources()["customer"]
            _, expected = record_writes.coerce(
                session, resource, {ENUM_FIELD: ENUM_BAD}, creating=False
            )
        assert problem["message"] == expected[0]["message"]
        # And the value as written, so the report reads beside the spreadsheet.
        assert problem["value"] == ENUM_BAD
        assert problem["line"] == 2
    finally:
        _discard(client, headers, body["id"])


def test_two_columns_onto_one_field_is_refused_with_both_named(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    body = _begin(client, headers, _csv([{"a": "x", "b": "y"}])).get_json()

    try:
        answer = client.put(
            f"{IMPORTS}/{body['id']}/mapping",
            json={"column_mapping": {"a": "name", "b": "name"}},
            headers=headers,
        )
        assert answer.status_code == 400
        # The quiet one: the second column would silently win.
        assert set(answer.get_json()["details"]["columns"]) == {"a", "b"}
    finally:
        _discard(client, headers, body["id"])


def test_a_column_that_is_not_in_the_file_is_refused(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    body = _begin(client, headers, _csv(_rows(1))).get_json()

    try:
        answer = client.put(
            f"{IMPORTS}/{body['id']}/mapping",
            json={"column_mapping": {"nonexistent": "name"}},
            headers=headers,
        )
        assert answer.status_code == 400
        assert answer.get_json()["details"]["columns"] == ["nonexistent"]
    finally:
        _discard(client, headers, body["id"])
