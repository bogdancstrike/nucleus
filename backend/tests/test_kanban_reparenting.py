"""Kanban boards (§18): kanban reparenting."""

from __future__ import annotations

import pytest

from tests.kanban_support import BOARDS, PREFIX, _authenticate, _board, _card, _open  # noqa: F401


@pytest.mark.database
def test_deleting_a_story_re_parents_its_tasks_rather_than_taking_them(client, monkeypatch):
    """A story removed by mistake must not take three tasks' history with it."""
    headers = _authenticate(monkeypatch)
    created = _board(client, headers)
    epic = _card(client, headers, created["id"], kind="EPIC", title="An epic")
    story = _card(
        client, headers, created["id"], kind="STORY", title="A story", parent_id=epic["id"]
    )
    task = _card(
        client, headers, created["id"], kind="TASK", title="A task", parent_id=story["id"]
    )

    removed = client.delete(
        f"{PREFIX}/api/kanban/cards/{story['id']}", headers=headers
    ).get_json()
    assert removed["reparented"] == 1

    survivor = client.get(
        f"{PREFIX}/api/kanban/cards/{task['id']}", headers=headers
    ).get_json()
    assert survivor["id"] == task["id"]
    # Given to the grandparent, which is where a reader would look for it.
    assert survivor["parent_id"] == epic["id"]


@pytest.mark.database
def test_the_lane_order_is_applied_whole_or_refused(client, monkeypatch):
    """A drag produces one arrangement; a series of swaps is a series of
    states a concurrent reader can observe."""
    headers = _authenticate(monkeypatch)
    created = _board(client, headers)
    lanes = _open(client, headers, created["id"])["lanes"]
    reversed_ids = [lane["id"] for lane in reversed(lanes)]

    applied = client.put(
        f"{BOARDS}/{created['id']}/lanes", json={"lane_ids": reversed_ids}, headers=headers
    )
    assert applied.status_code == 200
    body = _open(client, headers, created["id"])
    assert [lane["id"] for lane in body["lanes"]] == reversed_ids

    # A partial order is refused rather than half-applied.
    refused = client.put(
        f"{BOARDS}/{created['id']}/lanes",
        json={"lane_ids": reversed_ids[:2]},
        headers=headers,
    )
    assert refused.status_code == 400
    assert "exactly once" in refused.get_json()["message"]
