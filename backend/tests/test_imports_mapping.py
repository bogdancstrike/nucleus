"""Loading a spreadsheet somebody exported from something else (§29): imports mapping."""

from __future__ import annotations

from sqlalchemy import select

from src.core.data.db import session_scope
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


def test_a_column_mapped_to_nothing_is_ignored_rather_than_refused(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    body = _begin(client, headers, _csv([{"name": "Import Test", "legacy": "x"}])).get_json()

    try:
        mapped = client.put(
            f"{IMPORTS}/{body['id']}/mapping",
            json={"column_mapping": {"name": "name", "legacy": ""}},
            headers=headers,
        ).get_json()
        # A deliberately ignored column is a normal answer, not an omission.
        assert mapped["column_mapping"] == {"name": "name"}
    finally:
        _discard(client, headers, body["id"])


def test_remapping_changes_which_rows_are_wrong(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    rows = [{"name": "Import Test Remap", "when": "not-a-date"}]
    body = _begin(client, headers, _csv(rows)).get_json()

    try:
        # Mapped onto a date field: the value is wrong.
        bad = client.put(
            f"{IMPORTS}/{body['id']}/mapping",
            json={"column_mapping": {"name": "name", "when": "last_contact_at"}},
            headers=headers,
        ).get_json()
        assert bad["invalid_rows"] == 1

        # Unmapped: the same file, and nothing wrong with it.
        good = client.put(
            f"{IMPORTS}/{body['id']}/mapping",
            json={"column_mapping": {"name": "name"}},
            headers=headers,
        ).get_json()
        assert good["invalid_rows"] == 0
        assert good["valid_rows"] == 1
    finally:
        _discard(client, headers, body["id"])


def test_the_preview_carries_the_line_number_from_the_file(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    body = _begin(client, headers, _csv(_rows(3))).get_json()

    try:
        preview = client.get(f"{IMPORTS}/{body['id']}", headers=headers).get_json()["preview"]
        # Row 1 is the header, so the first data row is line 2 — which is what
        # somebody needs to find it in the spreadsheet.
        assert [entry["line"] for entry in preview] == [2, 3, 4]
        assert preview[0]["source"]["name"] == "Import Test Customer 1"
    finally:
        _discard(client, headers, body["id"])


def test_an_import_creates_the_records_it_previewed(client, monkeypatch):
    from src.models.business import Customer

    headers = _authenticate(monkeypatch)
    body = _begin(client, headers, _csv(_rows(3))).get_json()
    client.put(
        f"{IMPORTS}/{body['id']}/mapping",
        json={"column_mapping": {"name": "name", "email": "email", "segment": "segment"}},
        headers=headers,
    )

    answer = _execute(client, headers, body["id"])
    assert answer.status_code == 202, answer.get_json()

    done = client.get(f"{IMPORTS}/{body['id']}", headers=headers).get_json()
    assert done["status"] == "COMPLETED"
    assert done["imported_rows"] == 3

    with session_scope() as session:
        made = session.scalars(
            select(Customer).where(Customer.name.like("Import Test Customer %"))
        ).all()
        assert len(made) == 3
        # Named by the server, as every create is — `customer` calls its
        # identifier `code`, which is why the resource declares the field
        # rather than the writer assuming one. A file does not get to choose
        # it, and none of these rows carried one.
        assert all(row.code.startswith("CUS-") for row in made)
        assert len({row.code for row in made}) == 3
