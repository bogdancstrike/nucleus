"""Loading a spreadsheet somebody exported from something else (§29): imports reading mapping."""

from __future__ import annotations

from tests.imports_support import (  # noqa: F401
    IMPORTS,
    _authenticate,
    _begin,
    _csv,
    _discard,
    _required,
    _rows,
    pytestmark,
)


def test_a_file_is_read_and_a_mapping_proposed(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    response = _begin(client, headers, _csv(_rows()))
    assert response.status_code == 201, response.get_json()
    body = response.get_json()

    try:
        assert body["reference"].startswith("IMP-")
        assert body["status"] == "DRAFT"
        assert body["step"] == "MAPPING"
        assert body["total_rows"] == 3
        assert [column["name"] for column in body["detected_columns"]] == [
            "name",
            "email",
            "segment",
        ]
        # Proposed, not applied: the mapping step exists because the guess is
        # sometimes wrong.
        assert body["column_mapping"] == {"name": "name", "email": "email", "segment": "segment"}
        assert body["dialect"]["label"] == "comma"
        assert body["dialect"]["consistent"] is True
    finally:
        _discard(client, headers, body["id"])


def test_a_semicolon_file_is_read_without_being_told(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    body = _begin(client, headers, _csv(_rows(), delimiter=";", bom=True)).get_json()
    try:
        assert body["delimiter"] == ";"
        assert body["total_rows"] == 3
        # And the BOM did not become part of the first column's name, which is
        # what would have made it unmappable.
        assert body["detected_columns"][0]["name"] == "name"
    finally:
        _discard(client, headers, body["id"])


def test_a_delimiter_can_be_overridden_when_the_guess_is_wrong(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    # A single-column file whose one value contains a comma: read as CSV it is
    # two columns, which is exactly the case somebody has to override.
    body = _begin(
        client, headers, 'name\n"Ada, Countess"\n', delimiter="|"
    ).get_json()
    try:
        assert body["delimiter"] == "|"
        assert [column["name"] for column in body["detected_columns"]] == ["name"]
    finally:
        _discard(client, headers, body["id"])


def test_the_wizard_says_which_required_fields_have_no_column(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    required = _required(client, headers)
    assert required, "the target declares no required fields, so this proves nothing"

    body = _begin(client, headers, _csv([{"segment": "SMB"}])).get_json()
    try:
        # Derived from the mapping rather than stored, so it changes when the
        # mapping does — and the execute is refused while it is non-empty.
        assert set(body["unmapped_required"]) == set(required)
        assert body["can_execute"] is False
    finally:
        _discard(client, headers, body["id"])


def test_mapping_validates_in_the_same_call(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    body = _begin(client, headers, _csv(_rows())).get_json()

    try:
        answer = client.put(
            f"{IMPORTS}/{body['id']}/mapping",
            json={"column_mapping": {"name": "name", "email": "email", "segment": "segment"}},
            headers=headers,
        )
        assert answer.status_code == 200, answer.get_json()
        mapped = answer.get_json()

        # One call, because a mapping change changes which rows are wrong: a
        # separate Validate press would be a step whose answer is known.
        assert mapped["status"] == "VALIDATED"
        assert mapped["step"] == "PREVIEW"
        assert mapped["valid_rows"] == 3
        assert mapped["can_execute"] is True
    finally:
        _discard(client, headers, body["id"])
