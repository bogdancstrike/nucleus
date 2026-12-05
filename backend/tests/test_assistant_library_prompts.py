"""Saved prompts: a person's reusable prompts, the most recently used first."""

from __future__ import annotations

import pytest

from tests.assistant_support import BASE, _auth

pytestmark = pytest.mark.database

PROMPTS = f"{BASE}/prompts"


def _save(client, headers, title, text="Summarise this week's tickets."):
    answer = client.post(PROMPTS, json={"title": title, "text": text}, headers=headers)
    assert answer.status_code == 201, answer.get_json()
    return answer.get_json()


def test_prompts_are_saved_edited_used_and_deleted(client, monkeypatch):
    h = _auth(monkeypatch)
    first = _save(client, h, "Weekly tickets")
    second = _save(client, h, "Overdue tasks", "Which tasks are overdue?")
    assert first["used_at"] is None and first["text"] == "Summarise this week's tickets."
    for bad in ({"title": "", "text": "x"}, {"title": "x" * 81, "text": "x"}, {"title": "ok", "text": " "},
                {"title": "ok", "text": "x" * 4001}):
        assert client.post(PROMPTS, json=bad, headers=h).status_code == 400, bad

    listed = [p["id"] for p in client.get(PROMPTS, headers=h).get_json()["items"]]
    assert listed.index(second["id"]) < listed.index(first["id"])  # never used: newest first
    used = client.post(f"{PROMPTS}/{first['id']}/use", headers=h).get_json()
    assert used["used_at"]
    assert client.get(PROMPTS, headers=h).get_json()["items"][0]["id"] == first["id"]

    edited = client.patch(f"{PROMPTS}/{second['id']}", json={"title": "Late tasks", "text": "Late?"}, headers=h)
    assert edited.get_json()["title"] == "Late tasks" and edited.get_json()["text"] == "Late?"
    assert client.patch(f"{PROMPTS}/{second['id']}", json={"text": ""}, headers=h).status_code == 400
    assert client.delete(f"{PROMPTS}/{second['id']}", headers=h).get_json() == {"id": second["id"], "deleted": True}
    assert client.delete(f"{PROMPTS}/{second['id']}", headers=h).status_code == 404


def test_somebody_elses_prompt_is_not_there(client, monkeypatch):
    theirs = _save(client, _auth(monkeypatch, "manager", "manager"), "Theirs")
    h = _auth(monkeypatch)
    assert client.post(f"{PROMPTS}/{theirs['id']}/use", headers=h).status_code == 404
    assert client.patch(f"{PROMPTS}/{theirs['id']}", json={"title": "Mine"}, headers=h).status_code == 404
    assert theirs["id"] not in {p["id"] for p in client.get(PROMPTS, headers=h).get_json()["items"]}


def test_the_library_needs_a_token(client):
    for url in (PROMPTS, f"{BASE}/projects", f"{BASE}/tools"):
        assert client.get(url).status_code == 401
