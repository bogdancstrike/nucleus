"""The wiki and meeting notes (§48–49): docs wiki spaces."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.docs_support import DOCS, _page, people, space  # noqa: F401


def test_the_wiki_needs_a_bearer_token(client):
    assert client.get(f"{DOCS}/spaces").status_code == 401
    assert client.get(f"{DOCS}/search?q=x").status_code == 401


@pytest.mark.database
def test_spaces_are_listed_counted_renamed_and_removed(client, people, space):
    duplicate = client.post(f"{DOCS}/spaces", json={"name": space["name"]}, headers=people["admin"])
    assert duplicate.status_code == 409
    assert client.post(f"{DOCS}/spaces", json={"name": "  "}, headers=people["admin"]).status_code == 400

    _page(client, people["admin"], space["id"], title="One")
    listing = client.get(f"{DOCS}/spaces", headers=people["user"]).get_json()
    row = next(item for item in listing["items"] if item["id"] == space["id"])
    assert row["page_count"] == 1
    assert listing["can_edit"] is False
    assert client.get(f"{DOCS}/spaces", headers=people["admin"]).get_json()["can_edit"] is True

    renamed = client.put(f"{DOCS}/spaces/{space['id']}",
                         json={"name": "Renamed", "description": "About", "icon": "🧪"},
                         headers=people["admin"]).get_json()
    assert (renamed["name"], renamed["description"], renamed["icon"]) == ("Renamed", "About", "🧪")
    assert client.put(f"{DOCS}/spaces/{space['id']}", json={"name": ""},
                      headers=people["admin"]).status_code == 400

    # A viewer reads but does not write.
    assert client.post(f"{DOCS}/spaces", json={"name": "Nope"}, headers=people["user"]).status_code == 403
    assert client.delete(f"{DOCS}/spaces/{space['id']}", headers=people["manager"]).status_code == 403
    assert client.delete(f"{DOCS}/spaces/{space['id']}", headers=people["admin"]).get_json()["deleted"] is True
    assert client.get(f"{DOCS}/spaces/{space['id']}", headers=people["admin"]).status_code == 404


@pytest.mark.database
def test_a_page_starts_from_a_template_and_nests_in_a_tree(client, people, space):
    templates = client.get(f"{DOCS}/templates", headers=people["user"]).get_json()["items"]
    assert {item["key"] for item in templates} == {"blank", "meeting", "runbook", "spec", "retro"}
    assert all(item["blocks"] for item in templates)

    runbook = _page(client, people["admin"], space["id"], template="runbook")
    assert runbook["title"] == "Runbook"
    assert runbook["template"] == "runbook"
    assert any(block["kind"] == "code" for block in runbook["blocks"])
    assert runbook["version"] == 1 and runbook["can_edit"] is True

    child = _page(client, people["admin"], space["id"], title="Child", parent_id=runbook["id"])
    grandchild = _page(client, people["admin"], space["id"], title="Grandchild", parent_id=child["id"])
    assert [crumb["title"] for crumb in grandchild["breadcrumbs"]] == ["Runbook", "Child"]

    tree = client.get(f"{DOCS}/spaces/{space['id']}", headers=people["user"]).get_json()
    assert {item["title"]: item["parent_id"] for item in tree["items"]} == {
        "Runbook": None, "Child": runbook["id"], "Grandchild": child["id"]}

    other = client.post(f"{DOCS}/spaces", json={"name": f"Other {uuid4().hex[:6]}"},
                        headers=people["admin"]).get_json()
    across = client.post(f"{DOCS}/pages", json={"space_id": other["id"], "title": "x",
                                                "parent_id": runbook["id"]}, headers=people["admin"])
    assert across.status_code == 400
    assert client.post(f"{DOCS}/pages", json={"space_id": space["id"], "template": "nope"},
                       headers=people["admin"]).status_code == 400
    assert client.post(f"{DOCS}/pages", json={"space_id": space["id"], "title": "x"},
                       headers=people["user"]).status_code == 403

    # Removing a page removes its branch.
    removed = client.delete(f"{DOCS}/pages/{runbook['id']}", headers=people["admin"]).get_json()
    assert removed["deleted"] == 3
    assert client.get(f"{DOCS}/pages/{grandchild['id']}", headers=people["admin"]).status_code == 404


@pytest.mark.database
@pytest.mark.parametrize("blocks, status", [
    ("not a list", 400),
    (["not an object"], 400),
    ([{"kind": "marquee"}], 400),
    ([{"kind": "list", "items": "x"}], 400),
    ([{"kind": "checklist", "items": "x"}], 400),
    ([{"kind": "table", "rows": ["x"]}], 400),
    ([{"kind": "text", "text": "x" * 20_001}], 400),
    ([{"kind": "text"}] * 401, 400),
    ([{"kind": "record", "resource_type": "task", "resource_id": "nope"}], 400),
])
def test_blocks_that_make_no_sense_are_refused(client, people, space, blocks, status):
    response = client.post(f"{DOCS}/pages", json={"space_id": space["id"], "title": "x", "blocks": blocks},
                           headers=people["admin"])
    assert response.status_code == status
