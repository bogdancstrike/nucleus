"""What each report-document block turns into, and what the files look like: report documents rendering."""

from __future__ import annotations

import pytest

from tests.report_documents_support import document  # noqa: F401
from src.services.analytics import report_documents as docs
from tests.personas import as_each
from tests.report_documents_blocks_support import DOCUMENTS, _data_url, _png  # noqa: F401


@pytest.mark.database
def test_a_document_round_trip_normalises_its_blocks_and_renders_both_formats(client, monkeypatch):
    headers = as_each(monkeypatch)
    admin = headers("admin")
    created = client.post(DOCUMENTS, json={
        "name": "Coverage review", "description": "  for the board  ",
        "page": {"orientation": "landscape", "size": "LETTER", "header": "Draft"},
        "blocks": [
            {"kind": "heading", "text": "Hello", "level": 7},
            {"kind": "TEXT", "text": "Body"},
            {"kind": "SPACER", "size": "huge"},
            {"kind": "REPORT", "show": "sideways"},
            {"kind": "CHART", "entity": "task", "chart": "zigzag", "dimension": "status", "aggregation": "",
             "show": "nope", "period": "this_month"},
            {"kind": "TABLE", "entity": "task", "columns": ["reference", "title"], "order": "asc", "limit": 9999},
            {"kind": "METRICS", "entity": "task", "metrics": ["open"]},
            {"kind": "DIVIDER"},
        ],
    }, headers=admin)
    assert created.status_code == 201, created.get_json()
    document = created.get_json()
    try:
        blocks = document["blocks"]
        assert blocks[0]["kind"] == "HEADING" and blocks[0]["level"] == 2
        assert blocks[2]["size"] == "medium" and blocks[3]["show"] == "both"
        assert blocks[4]["chart"] == "bar" and blocks[4]["show"] == "chart" and blocks[4]["aggregation"] == "count"
        assert blocks[5]["order"] == "asc" and blocks[5]["limit"] == docs.MAX_TABLE_ROWS
        assert document["description"] == "for the board"

        for fmt, magic in (("pdf", b"%PDF"), ("docx", b"PK")):
            rendered = client.post(f"{DOCUMENTS}/{document['id']}/render",
                                   json={"format": fmt, "images": {blocks[4]["id"]: _data_url(_png())}},
                                   headers=admin)
            assert rendered.status_code == 200, rendered.get_data(as_text=True)[:300]
            assert rendered.data.startswith(magic)
            assert rendered.headers["Content-Disposition"].endswith(f'coverage-review.{fmt}"')
        assert client.post(f"{DOCUMENTS}/{document['id']}/render", json={"format": "odt"},
                           headers=admin).status_code == 400
        assert client.post(f"{DOCUMENTS}/{document['id']}/render", json={"format": "pdf", "images": []},
                           headers=admin).status_code == 400
        again = client.get(f"{DOCUMENTS}/{document['id']}", headers=admin).get_json()
        assert again["render_count"] == 2

        # Clearing the description, and a copy of a copy is numbered.
        cleared = client.put(f"{DOCUMENTS}/{document['id']}", json={"description": ""}, headers=admin)
        assert cleared.status_code == 200 and cleared.get_json()["description"] is None
        first = client.post(f"{DOCUMENTS}/{document['id']}/duplicate", headers=admin).get_json()
        second = client.post(f"{DOCUMENTS}/{document['id']}/duplicate", headers=admin).get_json()
        assert first["name"] != second["name"] and first["scope"] == "PRIVATE"

        # Somebody who may read reports but not manage documents.
        analyst = headers("user")
        assert client.post(DOCUMENTS, json={"name": "Mine"}, headers=analyst).status_code in (403, 404)
        assert client.put(f"{DOCUMENTS}/{document['id']}", json={"name": "x"},
                            headers=analyst).status_code in (403, 404)
        assert client.delete(f"{DOCUMENTS}/{document['id']}", headers=analyst).status_code in (403, 404)
        assert client.get(f"{DOCUMENTS}/{document['id']}", headers=analyst).status_code == 404

        removed = client.delete(f"{DOCUMENTS}/{document['id']}", headers=admin)
        assert removed.status_code == 200 and removed.get_json()["deleted"] is True
        assert client.get(f"{DOCUMENTS}/{document['id']}", headers=admin).status_code == 404
    finally:
        pass
