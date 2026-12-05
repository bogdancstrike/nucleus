"""Data Explorer HTTP contract: auth, SQL queries and saved visibility: explorer query."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from tests.explorer_support import PREFIX, _authenticate  # noqa: F401


def test_explorer_endpoints_require_a_bearer_token(client):
    assert client.get(f"{PREFIX}/api/explorer/catalog").status_code == 401
    assert client.post(f"{PREFIX}/api/explorer/query", json={}).status_code == 401
    assert client.get(f"{PREFIX}/api/saved-searches").status_code == 401


@pytest.mark.database
def test_catalogue_is_live_and_drives_the_query_contract(client, monkeypatch):
    response = client.get(f"{PREFIX}/api/explorer/catalog", headers=_authenticate(monkeypatch))

    assert response.status_code == 200
    tasks = next(item for item in response.get_json()["items"] if item["key"] == "task")
    assert tasks["record_count"] > 0
    status = next(field for field in tasks["fields"] if field["name"] == "status")
    assert {"eq", "not_in", "empty"}.issubset(status["operators"])
    assert status["choices"]


@pytest.mark.database
def test_query_combines_simple_and_nested_conditions_in_sql(client, monkeypatch):
    from src.core.data.db import session_scope
    from src.models.business import Task

    with session_scope() as session:
        sample = session.scalars(select(Task).where(Task.deleted_at.is_(None)).limit(1)).one()

    response = client.post(
        f"{PREFIX}/api/explorer/query", headers=_authenticate(monkeypatch),
        json={
            "resource_type": "task", "query_text": sample.reference,
            "condition_tree": {
                "type": "group", "conjunction": "AND", "children1": {
                    "status": {"type": "rule", "properties": {
                        "field": "status", "operator": "select_equals", "value": [sample.status],
                    }},
                },
            },
            "columns": ["reference", "title", "status"], "page": 1, "page_size": 10,
        },
    )

    assert response.status_code == 200
    body = response.get_json()
    assert body["total"] == 1
    assert body["items"][0]["reference"] == sample.reference
    assert "Status =" in body["condition_text"]
    assert body["rule_count"] == 1


@pytest.mark.database
def test_query_rejects_unknown_resources_and_operators(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    unknown = client.post(
        f"{PREFIX}/api/explorer/query", headers=headers,
        json={"resource_type": "secrets"},
    )
    invalid = client.post(
        f"{PREFIX}/api/explorer/query", headers=headers,
        json={"resource_type": "task", "condition_tree": {
            "type": "rule", "properties": {
                "field": "progress", "operator": "contains", "value": ["5"],
            },
        }},
    )

    assert unknown.status_code == 400
    assert "task" in unknown.get_json()["details"]["available"]
    assert invalid.status_code == 400
    assert "cannot be applied" in invalid.get_json()["message"]


@pytest.mark.database
def test_explorer_checks_live_rbac_after_jwt_verification(client, monkeypatch):
    _authenticate(monkeypatch, "user", "viewer")
    monkeypatch.setattr("src.core.auth.users.permissions_for", lambda *_args: set())

    response = client.get(
        f"{PREFIX}/api/explorer/catalog",
        headers={"Authorization": "Bearer verified-but-unprivileged"},
    )

    assert response.status_code == 403
    assert response.get_json()["details"]["missing"] == ["records.view"]
