"""End to end: one ticket's life through the API — raised, edited, undone, discussed, tagged, starred, found, retired."""

from __future__ import annotations

import uuid

import pytest

from tests.personas import PREFIX, sign_in

pytestmark = pytest.mark.database

RECORDS = f"{PREFIX}/api/records/ticket"


def _value(detail: dict, name: str):
    return next(field["value"] for field in detail["fields"] if field["name"] == name)


def test_a_ticket_from_raised_to_retired(client, monkeypatch):
    headers = sign_in(monkeypatch, "admin")
    title = f"Flow ticket {uuid.uuid4().hex[:8]}"

    raised = client.post(RECORDS, json={"subject": title, "priority": "LOW"}, headers=headers)
    assert raised.status_code == 201, raised.get_json()
    ticket = raised.get_json()
    record = f"{RECORDS}/{ticket['id']}"

    assert client.put(record, json={"priority": "HIGH"}, headers=headers).status_code == 200
    assert _value(client.get(record, headers=headers).get_json(), "priority") == "HIGH"

    versions = client.get(f"{record}/versions", headers=headers).get_json()["versions"]
    low = [v for v in versions if v["state"].get("priority") == "LOW"]
    assert low, versions
    restored = client.post(f"{record}/versions/restore", json={"version": low[0]["number"], "fields": ["priority"]},
                           headers=headers)
    assert restored.status_code == 200 and restored.get_json()["restored"] == ["priority"]
    assert _value(client.get(record, headers=headers).get_json(), "priority") == "LOW"

    said = client.post(f"{PREFIX}/api/comments", json={"resource_type": "ticket", "resource_id": ticket["id"],
                                                       "body": "Looking into it"}, headers=headers)
    assert said.status_code == 201, said.get_json()

    tagged = client.put(f"{record}/tags", json={"tags": []}, headers=headers)
    assert tagged.status_code == 200, tagged.get_json()

    starred = client.post(f"{PREFIX}/favorites", json={"resource_type": "ticket", "resource_id": ticket["id"],
                                                        "label": title, "url": f"/tickets/{ticket['id']}"},
                          headers=headers)
    assert starred.status_code == 201, starred.get_json()

    found = client.get(f"{PREFIX}/api/search/global", query_string={"q": title}, headers=headers).get_json()
    assert any(item["id"] == ticket["id"] for group in found["groups"] for item in group["items"])

    history = client.get(f"{PREFIX}/api/audit/timeline",
                         query_string={"resource_type": "ticket", "resource_id": ticket["id"]}, headers=headers)
    assert history.status_code == 200 and history.get_json()["items"]

    assert client.delete(record, headers=headers).status_code in (200, 204)
    assert client.get(record, headers=headers).status_code == 404
