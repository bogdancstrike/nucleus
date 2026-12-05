"""Kanban boards (§18): the edits the drag-and-drop tests do not reach: kanban editing boards."""

from __future__ import annotations

import pytest

from tests.kanban_editing_support import API, BOARDS, _authenticate, _board, _card, _open  # noqa: F401

pytestmark = pytest.mark.database


def test_a_board_can_be_renamed_archived_and_deleted(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    board = _board(client, headers, description="first")

    blank = client.put(f"{BOARDS}/{board['id']}", json={"name": "  "}, headers=headers)
    assert blank.status_code == 400

    changed = client.put(
        f"{BOARDS}/{board['id']}",
        json={
            "name": "Renamed board",
            "description": "  ",
            "is_archived": True,
            "scope": "PRIVATE",
            "member_ids": [],
        },
        headers=headers,
    )
    assert changed.status_code == 200, changed.get_data(as_text=True)
    body = changed.get_json()
    assert body["name"] == "Renamed board"
    assert body["is_archived"] is True

    removed = client.delete(f"{BOARDS}/{board['id']}", headers=headers)
    assert removed.status_code == 200
    assert removed.get_json()["deleted"] is True
    assert client.get(f"{BOARDS}/{board['id']}", headers=headers).status_code == 404


def test_a_board_needs_a_name(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    assert client.post(BOARDS, json={"name": ""}, headers=headers).status_code == 400
    assert client.post(BOARDS, json=["not", "an", "object"], headers=headers).status_code == 400


def test_lanes_are_named_limited_and_have_one_done(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    board = _board(client, headers)

    assert (
        client.post(f"{BOARDS}/{board['id']}/lanes", json={"name": ""}, headers=headers).status_code
        == 400
    )
    created = client.post(
        f"{BOARDS}/{board['id']}/lanes",
        json={"name": "Shipped", "is_done": True, "wip_limit": "3"},
        headers=headers,
    )
    assert created.status_code == 201, created.get_data(as_text=True)
    lane = created.get_json()
    assert lane["is_done"] is True and lane["wip_limit"] == 3

    lanes = _open(client, headers, board["id"])["lanes"]
    assert [item["is_done"] for item in lanes].count(True) == 1

    other = lanes[0]
    bad_limit = client.put(
        f"{API}/lanes/{other['id']}", json={"wip_limit": "lots"}, headers=headers
    )
    assert bad_limit.status_code == 400
    assert (
        client.put(f"{API}/lanes/{other['id']}", json={"name": " "}, headers=headers).status_code
        == 400
    )
    renamed = client.put(
        f"{API}/lanes/{other['id']}",
        json={"name": "Inbox", "wip_limit": "", "is_done": True},
        headers=headers,
    )
    assert renamed.status_code == 200
    assert renamed.get_json()["name"] == "Inbox"
    after = _open(client, headers, board["id"])["lanes"]
    done = [item["id"] for item in after if item["is_done"]]
    assert done == [other["id"]], "moving 'done' clears it from the previous lane"

    # And it can be switched off again.
    cleared = client.put(f"{API}/lanes/{other['id']}", json={"is_done": False}, headers=headers)
    assert cleared.get_json()["is_done"] is False


def test_a_lane_deleted_with_a_named_destination_sends_its_cards_there(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    board = _board(client, headers)
    lanes = _open(client, headers, board["id"])["lanes"]
    source, target = lanes[0], lanes[-1]
    _card(client, headers, board["id"], title="Travelling", lane_id=source["id"])

    wrong = client.delete(
        f"{API}/lanes/{source['id']}",
        query_string={"move_to": "00000000-0000-0000-0000-000000000000"},
        headers=headers,
    )
    assert wrong.status_code == 400

    moved = client.delete(
        f"{API}/lanes/{source['id']}", query_string={"move_to": target["id"]}, headers=headers
    )
    assert moved.status_code == 200, moved.get_data(as_text=True)
    after = _open(client, headers, board["id"])
    destination = next(lane for lane in after["lanes"] if lane["id"] == target["id"])
    assert "Travelling" in {card["title"] for card in destination["cards"]}
