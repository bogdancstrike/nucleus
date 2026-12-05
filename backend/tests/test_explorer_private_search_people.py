"""Data Explorer HTTP contract: auth, SQL queries and saved visibility: explorer private search people."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.explorer_support import PREFIX, _authenticate, created_searches  # noqa: F401


@pytest.mark.database
def test_transfer_refuses_a_recipient_who_cannot_receive(client, monkeypatch, created_searches):
    headers = _authenticate(monkeypatch)
    created = client.post(
        f"{PREFIX}/api/saved-searches", headers=headers,
        json={
            "name": f"Nowhere {uuid4()}", "resource_type": "task",
            "columns": ["reference", "title"], "sort": "updated_at", "order": "desc",
            "page_size": 25, "view_mode": "table",
        },
    ).get_json()
    created_searches.append(created["id"])

    nobody = client.post(
        f"{PREFIX}/api/saved-searches/{created['id']}/transfer", headers=headers,
        json={"owner_id": str(uuid4())},
    )
    itself = client.post(
        f"{PREFIX}/api/saved-searches/{created['id']}/transfer", headers=headers,
        json={"owner_id": created["owner"]["id"]},
    )

    assert nobody.status_code == 400
    assert itself.status_code == 400
    assert "already belongs" in itself.get_json()["message"]


@pytest.mark.database
def test_the_people_directory_answers_a_share_picker(client, monkeypatch):
    headers = _authenticate(monkeypatch, "user", "viewer")

    everyone = client.get(f"{PREFIX}/api/directory/people", headers=headers)
    searched = client.get(f"{PREFIX}/api/directory/people?q=manager", headers=headers)

    assert everyone.status_code == 200
    body = everyone.get_json()
    assert body["total"] > 0
    assert len(body["items"]) <= 50
    person = body["items"][0]
    assert set(person) == {
        "id", "name", "email", "username", "job_title", "avatar_url", "initials", "is_me",
    }
    assert searched.status_code == 200
    assert all(
        "manager" in (item["name"] + item["email"] + item["username"] + (item["job_title"] or "")).lower()
        for item in searched.get_json()["items"]
    )


def test_the_people_directory_requires_a_token(client):
    assert client.get(f"{PREFIX}/api/directory/people").status_code == 401


@pytest.mark.database
def test_the_result_echoes_what_was_searched_for_so_matches_can_be_marked(client, monkeypatch):
    """§6 highlighting marks the executed term, not the one being typed."""
    response = client.post(
        f"{PREFIX}/api/explorer/query", headers=_authenticate(monkeypatch),
        json={"resource_type": "task", "query_text": "  audit  ", "page_size": 5},
    )

    body = response.get_json()
    assert body["query_text"] == "audit"
    # `tags` joined them when the vocabulary shipped (§37): typing a tag name
    # into a list's search box finding the records carrying it is what anybody
    # would expect, and the array column is cast to text for the same `ilike`
    # every other searchable field uses.
    assert set(body["searchable"]) == {"reference", "title", "description", "tags"}
    assert body["total"] > 0


@pytest.mark.database
def test_a_facet_filter_sent_as_a_list_narrows_the_same_way_as_a_string(client, monkeypatch):
    """The explorer posts JSON, where `?priority=CRITICAL` is `["CRITICAL"]`.

    Stringifying that list produced `"['CRITICAL']"` and a filter that matched
    nothing — an empty table rather than an error, which is the hardest kind of
    wrong answer to notice.
    """
    headers = _authenticate(monkeypatch)
    body = {"resource_type": "task", "columns": ["reference", "priority"], "page_size": 10}

    as_list = client.post(
        f"{PREFIX}/api/explorer/query", headers=headers,
        json={**body, "filters": {"priority": ["CRITICAL"]}},
    ).get_json()
    as_text = client.post(
        f"{PREFIX}/api/explorer/query", headers=headers,
        json={**body, "filters": {"priority": "CRITICAL"}},
    ).get_json()
    unfiltered = client.post(f"{PREFIX}/api/explorer/query", headers=headers, json=body).get_json()
    cleared = client.post(
        f"{PREFIX}/api/explorer/query", headers=headers,
        json={**body, "filters": {"priority": []}},
    ).get_json()

    assert as_list["total"] == as_text["total"] > 0
    assert as_list["total"] < unfiltered["total"]
    assert all(item["priority"] == "CRITICAL" for item in as_list["items"])
    # An emptied multi-select means "stop narrowing", not "match nothing".
    assert cleared["total"] == unfiltered["total"]
