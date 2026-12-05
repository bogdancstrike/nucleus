"""The wiki and meeting notes (§48–49): docs wiki history."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.docs_support import DOCS, _page, _user_id, people, space  # noqa: F401


@pytest.mark.database
def test_every_kind_of_block_is_kept_and_cleaned(client, people, space):
    file_id = str(uuid4())
    blocks = [
        {"id": "a", "kind": "heading", "text": "Title", "level": 7},
        {"id": "a", "kind": "text", "text": "Para **bold**"},
        {"kind": "list", "items": ["one", "two"], "ordered": True},
        {"kind": "checklist", "items": [{"text": "do", "done": True}, "junk"]},
        {"kind": "quote", "text": "q"},
        {"kind": "code", "text": "ls", "language": "bash"},
        {"kind": "callout", "text": "c", "tone": "neon"},
        {"kind": "image", "file_id": file_id, "caption": "pic"},
        {"kind": "table", "rows": [["h1", "h2"], ["a", "b"]], "header": False},
        {"kind": "divider"},
        {"kind": "chart", "entity": "ticket", "dimension": "status", "chart": "bar",
         "aggregation": "count", "filters": {"priority": "HIGH"}},
        {"kind": "report", "report_id": str(uuid4()), "show": "both"},
        {"kind": "action", "text": "Call the vendor", "assignee_id": str(_user_id("manager")),
         "due_date": "2026-12-01T00:00:00Z"},
    ]
    created = _page(client, people["admin"], space["id"], title="Kitchen sink", blocks=blocks)
    kept = created["blocks"]
    assert len({block["id"] for block in kept}) == len(kept), "duplicate ids are replaced"
    assert kept[0]["level"] == 2
    assert kept[3]["items"] == [{"text": "do", "done": True}]
    assert kept[6]["tone"] == "info"
    assert kept[7] == {"id": kept[7]["id"], "kind": "image", "file_id": file_id, "caption": "pic"}
    assert kept[8]["header"] is False
    assert kept[10]["filters"] == {"priority": "HIGH"}
    assert kept[12]["due_date"] == "2026-12-01" and kept[12]["task_id"] is None

    from src.services.collaboration.docs import plain_text

    text = plain_text("T", kept)
    assert "Para bold" in text and "h1 h2" in text and "do" in text


@pytest.mark.database
def test_saving_keeps_history_and_an_old_version_can_be_restored(client, people, space, monkeypatch):
    page = _page(client, people["admin"], space["id"], title="Policy",
                 blocks=[{"kind": "text", "text": "First draft"}])
    url = f"{DOCS}/pages/{page['id']}"

    # A burst of saves by the same person is one revision.
    first = client.put(url, json={"blocks": [{"kind": "text", "text": "Second draft"}],
                                  "expected_version": 1}, headers=people["admin"]).get_json()
    assert first["version"] == 1
    # Somebody else saving is a new version.
    second = client.put(url, json={"title": "Policy v2", "icon": "📜",
                                   "blocks": [{"kind": "text", "text": "Manager's edit"}]},
                        headers=people["manager"]).get_json()
    assert second["version"] == 2
    assert second["updated_by"]["name"] == "Mara Manager"

    stale = client.put(url, json={"title": "Late", "expected_version": 1}, headers=people["admin"])
    assert stale.status_code == 409

    history = client.get(f"{url}/revisions", headers=people["user"]).get_json()
    assert [item["version"] for item in history["items"]] == [2, 1]
    assert history["items"][0]["is_current"] is True
    oldest = history["items"][-1]
    old = client.get(f"{url}/revisions/{oldest['id']}", headers=people["user"]).get_json()
    assert old["blocks"][0]["text"] == "Second draft"
    assert client.get(f"{url}/revisions/{uuid4()}", headers=people["user"]).status_code == 404

    restored = client.post(f"{url}/revisions/{oldest['id']}/restore", headers=people["admin"]).get_json()
    assert restored["version"] == 3
    assert restored["blocks"][0]["text"] == "Second draft"
    assert restored["title"] == "Policy"
    history = client.get(f"{url}/revisions", headers=people["user"]).get_json()
    assert history["items"][0]["note"] == "Restored version 1"
    assert client.post(f"{url}/revisions/{oldest['id']}/restore", headers=people["user"]).status_code == 403
    assert client.put(url, json={"title": " "}, headers=people["admin"]).status_code == 400
