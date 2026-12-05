"""Data Explorer HTTP contract: auth, SQL queries and saved visibility: explorer lifecycle."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.explorer_support import PREFIX, _authenticate, created_searches  # noqa: F401


@pytest.mark.database
def test_saved_search_lifecycle_preserves_question_and_presentation(client, monkeypatch, created_searches):
    headers = _authenticate(monkeypatch)
    name = f"Explorer test {uuid4()}"
    payload = {
        "name": name, "resource_type": "task", "scope": "PRIVATE",
        "query_text": "review", "condition_tree": {
            "type": "group", "conjunction": "AND", "children1": {
                "priority": {"type": "rule", "properties": {
                    "field": "priority", "operator": "select_any_in", "value": [["HIGH", "CRITICAL"]],
                }},
            },
        },
        "sort": "due_date", "order": "asc",
        "columns": ["reference", "title", "priority", "due_date"],
        "page_size": 50, "view_mode": "table",
    }
    created = client.post(f"{PREFIX}/api/saved-searches", headers=headers, json=payload)
    assert created.status_code == 201
    search = created.get_json()
    # Registered even though the test deletes them: `DELETE` is a soft delete,
    # and a soft-deleted row is still a row in the demo database.
    created_searches.append(search["id"])
    assert search["condition_text"].strip() == "Priority in ['HIGH', 'CRITICAL']"
    assert search["can_edit"] is True

    listed = client.get(
        f"{PREFIX}/api/saved-searches?resource_type=task", headers=headers,
    ).get_json()["items"]
    assert search["id"] in {item["id"] for item in listed}

    updated = client.put(
        f"{PREFIX}/api/saved-searches/{search['id']}", headers=headers,
        json={"name": f"{name} renamed", "is_favorite": True},
    )
    assert updated.status_code == 200
    assert updated.get_json()["is_favorite"] is True

    copied = client.post(
        f"{PREFIX}/api/saved-searches/{search['id']}/duplicate", headers=headers,
    )
    created_searches.append(copied.get_json()["id"])
    assert copied.status_code == 201
    assert copied.get_json()["scope"] == "PRIVATE"
    assert copied.get_json()["owner"]["id"] == search["owner"]["id"]

    # The suite runs against the same database the application uses, so what it
    # creates it also removes — a demo dataset silting up with "Explorer test
    # … (copy)" is a demo nobody wants to show anybody.
    assert client.delete(
        f"{PREFIX}/api/saved-searches/{copied.get_json()['id']}", headers=headers
    ).status_code == 204
    assert client.delete(f"{PREFIX}/api/saved-searches/{search['id']}", headers=headers).status_code == 204
    assert client.get(f"{PREFIX}/api/saved-searches/{search['id']}", headers=headers).status_code == 404
