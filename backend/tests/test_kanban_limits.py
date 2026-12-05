"""Kanban boards (§18): kanban limits."""

from __future__ import annotations

import pytest

from tests.kanban_support import BOARDS, PREFIX, _authenticate, _board, _card, _open  # noqa: F401


@pytest.mark.database
def test_the_last_lane_cannot_be_deleted(client, monkeypatch):
    """Its cards would have nowhere to go, which is the one case the move
    cannot solve."""
    headers = _authenticate(monkeypatch)
    created = _board(client, headers)
    lanes = _open(client, headers, created["id"])["lanes"]

    for lane in lanes[1:]:
        assert client.delete(
            f"{PREFIX}/api/kanban/lanes/{lane['id']}", headers=headers
        ).status_code == 200

    refused = client.delete(f"{PREFIX}/api/kanban/lanes/{lanes[0]['id']}", headers=headers)
    assert refused.status_code == 409
    assert "at least one lane" in refused.get_json()["message"]


@pytest.mark.database
def test_a_lane_over_its_limit_is_reported_and_never_enforced(client, monkeypatch):
    """A limit somebody set last month must not stop them moving an urgent
    card today — a board that argues gets worked around, in a spreadsheet."""
    headers = _authenticate(monkeypatch)
    created = _board(client, headers)
    lanes = _open(client, headers, created["id"])["lanes"]
    lane = lanes[2]

    limited = client.put(
        f"{PREFIX}/api/kanban/lanes/{lane['id']}", json={"wip_limit": 1}, headers=headers
    )
    assert limited.status_code == 200

    for index in range(3):
        # Every one of these is accepted. The limit is advice.
        _card(client, headers, created["id"], title=f"Over {index}", lane_id=lane["id"])

    body = _open(client, headers, created["id"])
    reported = next(item for item in body["lanes"] if item["id"] == lane["id"])
    assert reported["wip_limit"] == 1
    assert reported["total"] == 3
    assert reported["over_limit"] is True


@pytest.mark.database
def test_a_limit_of_zero_is_refused_because_it_is_not_a_limit(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    created = _board(client, headers)
    lane = _open(client, headers, created["id"])["lanes"][0]

    refused = client.put(
        f"{PREFIX}/api/kanban/lanes/{lane['id']}", json={"wip_limit": 0}, headers=headers
    )
    assert refused.status_code == 400
    assert "at least 1" in refused.get_json()["message"]


@pytest.mark.database
def test_a_story_cannot_be_hung_off_a_task(client, monkeypatch):
    """The rule is stated once and the refusal says which pairing it was."""
    headers = _authenticate(monkeypatch)
    created = _board(client, headers)
    task = _card(client, headers, created["id"], kind="TASK", title="A task")

    refused = client.post(
        f"{BOARDS}/{created['id']}/cards",
        json={"title": "A story", "kind": "STORY", "parent_id": task["id"]},
        headers=headers,
    )
    assert refused.status_code == 400
    assert "cannot hold" in refused.get_json()["message"]
    assert refused.get_json()["details"]["parent"] == "TASK"


@pytest.mark.database
def test_an_epic_holds_a_story_and_a_story_holds_a_task(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    created = _board(client, headers)
    epic = _card(client, headers, created["id"], kind="EPIC", title="An epic")
    story = _card(
        client, headers, created["id"], kind="STORY", title="A story", parent_id=epic["id"]
    )
    task = _card(
        client, headers, created["id"], kind="TASK", title="A task", parent_id=story["id"]
    )

    body = client.get(f"{PREFIX}/api/kanban/cards/{story['id']}", headers=headers).get_json()
    assert body["parent"]["id"] == epic["id"]
    assert [child["id"] for child in body["children"]] == [task["id"]]
    # And what it *may* be re-parented to is the same rule, offered rather
    # than left to be guessed (§76).
    assert [option["id"] for option in body["parent_options"]] == [epic["id"]]
