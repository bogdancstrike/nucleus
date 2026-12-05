"""The wiki and meeting notes (§48–49): docs wiki pages."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.docs_support import DOCS, PREFIX, _page, people, space  # noqa: F401


@pytest.mark.database
def test_moving_a_page_reorders_siblings_and_refuses_a_loop(client, people, space):
    a = _page(client, people["admin"], space["id"], title="A")
    b = _page(client, people["admin"], space["id"], title="B")
    c = _page(client, people["admin"], space["id"], title="C")
    child = _page(client, people["admin"], space["id"], title="A child", parent_id=a["id"])

    def order():
        items = client.get(f"{DOCS}/spaces/{space['id']}", headers=people["admin"]).get_json()["items"]
        return [item["title"] for item in items if item["parent_id"] is None]

    client.post(f"{DOCS}/pages/{c['id']}/move", json={"before_id": a["id"]}, headers=people["admin"])
    assert order() == ["C", "A", "B"]
    client.post(f"{DOCS}/pages/{c['id']}/move", json={"after_id": a["id"]}, headers=people["admin"])
    assert order() == ["A", "C", "B"]
    client.post(f"{DOCS}/pages/{a['id']}/move", json={"after_id": b["id"]}, headers=people["admin"])
    assert order() == ["C", "B", "A"]
    client.post(f"{DOCS}/pages/{a['id']}/move", json={"before_id": c["id"]}, headers=people["admin"])
    assert order() == ["A", "C", "B"]
    client.post(f"{DOCS}/pages/{b['id']}/move", json={}, headers=people["admin"])
    assert order()[-1] == "B"

    nested = client.post(f"{DOCS}/pages/{b['id']}/move", json={"parent_id": a["id"]},
                         headers=people["admin"]).get_json()
    assert nested["parent_id"] == a["id"]
    loop = client.post(f"{DOCS}/pages/{a['id']}/move", json={"parent_id": child["id"]}, headers=people["admin"])
    assert loop.status_code == 400
    itself = client.post(f"{DOCS}/pages/{a['id']}/move", json={"parent_id": a["id"]}, headers=people["admin"])
    assert itself.status_code == 400
    stranger = client.post(f"{DOCS}/pages/{c['id']}/move", json={"before_id": child["id"]},
                           headers=people["admin"])
    assert stranger.status_code == 400

    other = client.post(f"{DOCS}/spaces", json={"name": f"Elsewhere {uuid4().hex[:6]}"},
                        headers=people["admin"]).get_json()
    moved = client.post(f"{DOCS}/pages/{a['id']}/move", json={"space_id": other["id"]},
                        headers=people["admin"]).get_json()
    assert moved["space_id"] == other["id"]
    tree = client.get(f"{DOCS}/spaces/{other['id']}", headers=people["admin"]).get_json()
    assert {item["title"] for item in tree["items"]} == {"A", "A child", "B"}


@pytest.mark.database
def test_a_record_mentioned_in_a_page_lists_the_page(client, people, space):
    task = client.post(f"{PREFIX}/api/records/task", json={"title": "Backlink fixture"},
                       headers=people["admin"]).get_json()
    page = _page(client, people["admin"], space["id"], title="Design notes", blocks=[
        {"kind": "record", "resource_type": "task", "resource_id": task["id"], "label": "whatever"},
        {"kind": "record", "resource_type": "task", "resource_id": str(uuid4()), "label": "gone"},
    ])
    assert [(link["source"], link["resource_id"]) for link in page["links"]] == [("MENTION", task["id"])]
    assert page["links"][0]["label"] == "Backlink fixture", "the record's own label, not the block's"

    backlinks = client.get(f"{DOCS}/backlinks?resource_type=task&resource_id={task['id']}",
                           headers=people["user"]).get_json()
    assert [item["title"] for item in backlinks["items"]] == ["Design notes"]

    # Removing the block removes the link it made; a manual link stays.
    url = f"{DOCS}/pages/{page['id']}"
    client.put(url, json={"blocks": []}, headers=people["admin"])
    assert client.get(url, headers=people["admin"]).get_json()["links"] == []
    linked = client.post(f"{url}/links", json={"resource_type": "task", "resource_id": task["id"]},
                         headers=people["admin"]).get_json()["links"]
    assert linked[0]["source"] == "MANUAL"
    # Mentioning it again does not duplicate the link.
    again = client.post(f"{url}/links", json={"resource_type": "task", "resource_id": task["id"]},
                        headers=people["admin"]).get_json()["links"]
    assert len(again) == 1
    client.put(url, json={"blocks": [{"kind": "record", "resource_type": "task", "resource_id": task["id"]}]},
               headers=people["admin"])
    assert len(client.get(url, headers=people["admin"]).get_json()["links"]) == 1

    missing = client.post(f"{url}/links", json={"resource_type": "task", "resource_id": str(uuid4())},
                          headers=people["admin"])
    assert missing.status_code == 404
    assert client.delete(f"{url}/links/{uuid4()}", headers=people["admin"]).status_code == 404
    removed = client.delete(f"{url}/links/{linked[0]['id']}", headers=people["admin"]).get_json()
    assert removed["links"] == []


@pytest.mark.database
def test_search_finds_titles_first_then_words_in_the_body(client, people, space):
    marker = uuid4().hex[:8]
    _page(client, people["admin"], space["id"], title="Body hit",
          blocks=[{"kind": "text", "text": f"The {marker} rotation happens weekly."}])
    _page(client, people["admin"], space["id"], title=f"{marker} handbook")

    found = client.get(f"{DOCS}/search?q={marker}", headers=people["user"]).get_json()
    assert [item["title"] for item in found["items"]] == [f"{marker} handbook", "Body hit"]
    assert marker in found["items"][1]["snippet"]
    scoped = client.get(f"{DOCS}/search?q={marker}&space_id={space['id']}", headers=people["user"]).get_json()
    assert scoped["total"] == 2
    assert client.get(f"{DOCS}/search?q=a", headers=people["user"]).get_json()["total"] == 0

    recent = client.get(f"{DOCS}/pages", headers=people["user"]).get_json()["items"]
    assert recent and recent[0]["title"] in (f"{marker} handbook", "Body hit")

    from src.services.collaboration.docs import _snippet

    assert _snippet("x" * 300, "zzz") == "x" * 160
    assert _snippet("a" * 100 + "needle" + "b" * 200, "needle").startswith("…")
