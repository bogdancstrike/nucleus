"""Loading a spreadsheet somebody exported from something else (§29): imports reading fields."""

from __future__ import annotations

from tests.imports_support import (  # noqa: F401
    IMPORTS,
    _authenticate,
    _begin,
    _csv,
    _discard,
    pytestmark,
)


def test_a_field_the_dataset_does_not_accept_is_refused(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    body = _begin(client, headers, _csv([{"a": "x"}])).get_json()

    try:
        answer = client.put(
            f"{IMPORTS}/{body['id']}/mapping",
            json={"column_mapping": {"a": "id"}},
            headers=headers,
        )
        assert answer.status_code == 400
        assert "editable" in answer.get_json()["details"]
    finally:
        _discard(client, headers, body["id"])
