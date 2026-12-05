"""Assistant projects: conversations grouped under instructions of their own (the `/assistant` library)."""

from __future__ import annotations

import pytest

from tests.assistant_support import BASE, _auth, _fake_model, _new, _script  # noqa: F401 - fixture

pytestmark = pytest.mark.database

PROJECTS = f"{BASE}/projects"


def _project(client, headers, **body):
    answer = client.post(PROJECTS, json={"name": "Renewals", **body}, headers=headers)
    assert answer.status_code == 201, answer.get_json()
    return answer.get_json()


def test_a_project_is_named_described_listed_and_refuses_what_does_not_fit(client, monkeypatch):
    h = _auth(monkeypatch)
    made = _project(client, h, name="  Q3   renewals ", instructions="  Quote the contract number. ")
    assert made["name"] == "Q3 renewals" and made["instructions"] == "Quote the contract number."
    assert made["conversation_count"] == 0 and made["created_at"]
    for bad in ({"name": ""}, {"name": "x" * 81}, {"name": 5}, {"name": "ok", "instructions": "x" * 4001}):
        assert client.post(PROJECTS, json=bad, headers=h).status_code == 400, bad

    url = f"{PROJECTS}/{made['id']}"
    renamed = client.patch(url, json={"name": "Renewals", "instructions": ""}, headers=h).get_json()
    assert renamed["name"] == "Renewals" and renamed["instructions"] == ""
    assert client.get(url, headers=h).get_json()["id"] == made["id"]
    assert made["id"] in {p["id"] for p in client.get(PROJECTS, headers=h).get_json()["items"]}


def test_conversations_are_filed_filtered_and_unfiled(client, monkeypatch):
    h = _auth(monkeypatch)
    project = _project(client, h)
    filed = _new(client, h, title="Filed one", project_id=project["id"])
    loose = _new(client, h, title="Loose one")
    assert filed["project_id"] == project["id"] and loose["project_id"] is None

    inside = client.get(f"{BASE}/conversations?project={project['id']}", headers=h).get_json()
    assert [c["id"] for c in inside["items"]] == [filed["id"]]
    unfiled = {c["id"] for c in client.get(f"{BASE}/conversations?project=none&page_size=100",
                                          headers=h).get_json()["items"]}
    assert loose["id"] in unfiled and filed["id"] not in unfiled
    assert client.get(PROJECTS + f"/{project['id']}", headers=h).get_json()["conversation_count"] == 1

    moved = client.patch(f"{BASE}/conversations/{loose['id']}", json={"project_id": project["id"]}, headers=h)
    assert moved.get_json()["project_id"] == project["id"]
    out = client.patch(f"{BASE}/conversations/{loose['id']}", json={"project_id": None}, headers=h)
    assert out.get_json()["project_id"] is None


def test_deleting_a_project_keeps_its_conversations(client, monkeypatch):
    h = _auth(monkeypatch)
    project = _project(client, h)
    convo = _new(client, h, project_id=project["id"])
    gone = client.delete(f"{PROJECTS}/{project['id']}", headers=h).get_json()
    assert gone == {"id": project["id"], "deleted": True, "unassigned": 1}
    assert client.get(f"{PROJECTS}/{project['id']}", headers=h).status_code == 404
    kept = client.get(f"{BASE}/conversations/{convo['id']}", headers=h)
    assert kept.status_code == 200 and kept.get_json()["project_id"] is None


def test_somebody_elses_project_is_not_there(client, monkeypatch):
    theirs = _project(client, _auth(monkeypatch, "manager", "manager"))
    h = _auth(monkeypatch)
    assert client.get(f"{PROJECTS}/{theirs['id']}", headers=h).status_code == 404
    assert client.patch(f"{PROJECTS}/{theirs['id']}", json={"name": "Mine"}, headers=h).status_code == 404
    assert client.post(f"{BASE}/conversations", json={"project_id": theirs["id"]}, headers=h).status_code == 404
    assert client.get(f"{BASE}/conversations?project={theirs['id']}", headers=h).status_code == 404
    assert theirs["id"] not in {p["id"] for p in client.get(PROJECTS, headers=h).get_json()["items"]}


def test_a_turn_in_a_project_is_sent_its_instructions_after_the_readers(client, monkeypatch):
    h = _auth(monkeypatch)
    project = _project(client, h, instructions="Always answer in French.")
    convo = _new(client, h, project_id=project["id"])
    fake = _script("Bien sûr.")
    answer = client.post(f"{BASE}/conversations/{convo['id']}/messages", json={"content": "Hello"}, headers=h)
    assert answer.status_code == 200
    answer.get_data()
    system = fake.calls[0]["messages"][0]["content"]
    assert "THIS PROJECT'S INSTRUCTIONS" in system and "<<<\nAlways answer in French.\n>>>" in system
