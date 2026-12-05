"""Loading a spreadsheet somebody exported from something else (§29): imports running."""

from __future__ import annotations

from tests.imports_support import (  # noqa: F401
    IMPORTS,
    _authenticate,
    _begin,
    _csv,
    _discard,
    pytestmark,
)


def test_an_unvalidated_import_is_refused_with_the_reason(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    body = _begin(client, headers, _csv([{"segment": "SMB"}])).get_json()

    try:
        answer = client.post(f"{IMPORTS}/{body['id']}/execute", headers=headers)
        assert answer.status_code == 409
        # Names the fields, because "not ready" leaves somebody to guess which
        # of eleven columns they have not mapped (§76).
        assert answer.get_json()["details"]["unmapped_required"]
    finally:
        _discard(client, headers, body["id"])


def test_a_file_with_no_valid_row_says_so_rather_than_running(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    rows = [{"name": "", "email": "", "segment": ""}]
    body = _begin(client, headers, _csv(rows)).get_json()

    try:
        client.put(
            f"{IMPORTS}/{body['id']}/mapping",
            json={"column_mapping": {"name": "name", "email": "email", "segment": "segment"}},
            headers=headers,
        )
        answer = client.post(f"{IMPORTS}/{body['id']}/execute", headers=headers)
        assert answer.status_code == 409
        assert "nothing to import" in answer.get_json()["message"]
    finally:
        _discard(client, headers, body["id"])
