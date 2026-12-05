"""Kanban boards (§18): the edits the drag-and-drop tests do not reach: kanban editing cards."""

from __future__ import annotations

import pytest

from tests.kanban_editing_support import API, BOARDS, _authenticate, _board, _card, _me, _open  # noqa: F401

pytestmark = pytest.mark.database


def test_the_lane_order_must_name_every_lane(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    board = _board(client, headers)
    lanes = _open(client, headers, board["id"])["lanes"]
    url = f"{BOARDS}/{board['id']}/lanes"

    assert client.put(url, json={"lane_ids": []}, headers=headers).status_code == 400
    assert client.put(url, json={"lane_ids": [lanes[0]["id"]]}, headers=headers).status_code == 400
    reversed_ids = [lane["id"] for lane in reversed(lanes)]
    applied = client.put(url, json={"lane_ids": reversed_ids}, headers=headers)
    assert applied.status_code == 200
    assert [lane["id"] for lane in applied.get_json()["lanes"]] == reversed_ids


def test_every_field_of_a_card_can_be_changed_and_validated(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    board = _board(client, headers)
    me = _me(client, headers)
    epic = _card(client, headers, board["id"], title="The epic", kind="EPIC")
    story = _card(client, headers, board["id"], title="The story", kind="STORY", parent_id=epic["id"])
    card = _card(client, headers, board["id"], title="Editable")
    url = f"{API}/cards/{card['id']}"

    refusals = [
        {"title": ""},
        {"kind": "SAGA"},
        {"priority": "WHENEVER"},
        {"labels": "not-a-list"},
        {"checklist": "not-a-list"},
        {"checklist": ["not-an-object"]},
        {"assignee_id": "not-a-uuid"},
        {"parent_id": "00000000-0000-0000-0000-000000000000"},
        {"parent_id": epic["id"]},  # an epic holds stories, not tasks
        {"due_date": "the thirty-first"},
    ]
    for payload in refusals:
        response = client.put(url, json=payload, headers=headers)
        assert response.status_code == 400, (payload, response.get_data(as_text=True))

    changed = client.put(
        url,
        json={
            "title": "Edited",
            "description": "  detail  ",
            "priority": "HIGH",
            "story_points": 5,
            "assignee_id": me,
            "labels": ["ux", " ux ", "", "backend"],
            "due_date": "2030-01-31",
            "checklist": [{"text": "first", "done": True}, {"text": "  "}, {"text": "second"}],
            "parent_id": story["id"],
        },
        headers=headers,
    )
    assert changed.status_code == 200, changed.get_data(as_text=True)
    body = changed.get_json()
    assert body["title"] == "Edited"
    assert body["labels"] == ["backend", "ux"]
    assert body["priority"] == "HIGH"
    assert body["parent_id"] == story["id"]
    assert body["due_date"] == "2030-01-31"
    assert body["checklist_done"] == 1 and len(body["checklist"]) == 2

    # Changing kind re-checks the parent: a story may not hold a story.
    assert client.put(url, json={"kind": "STORY"}, headers=headers).status_code == 400
    # Unparented, it may become anything that has no parent requirement.
    assert client.put(url, json={"parent_id": None}, headers=headers).status_code == 200
    assert client.put(url, json={"kind": "BUG"}, headers=headers).status_code == 200

    detail = client.get(url, headers=headers).get_json()
    assert detail["can_edit"] is True
    assert {option["id"] for option in detail["parent_options"]} >= {story["id"]}

    removed = client.delete(url, headers=headers)
    assert removed.status_code == 200
    assert client.get(url, headers=headers).status_code == 404


def test_a_card_is_created_only_where_it_belongs(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    board = _board(client, headers)
    cards = f"{BOARDS}/{board['id']}/cards"
    assert client.post(cards, json={"title": ""}, headers=headers).status_code == 400
    assert client.post(cards, json={"title": "x", "kind": "SAGA"}, headers=headers).status_code == 400
    assert (
        client.post(
            cards,
            json={"title": "x", "lane_id": "00000000-0000-0000-0000-000000000000"},
            headers=headers,
        ).status_code
        == 400
    )
    epic = _card(client, headers, board["id"], kind="EPIC", title="E")
    # An epic has no possible parents.
    assert client.get(f"{API}/cards/{epic['id']}", headers=headers).get_json()["parent_options"] == []


def test_a_card_created_with_a_due_date_says_which_day(client, monkeypatch):
    """Regression: the raw string reached the `Date` column and the reply was a 500."""
    headers = _authenticate(monkeypatch)
    board = _board(client, headers)
    card = _card(client, headers, board["id"], due_date="2031-06-15")
    assert card["due_date"] == "2031-06-15"
    refused = client.post(
        f"{BOARDS}/{board['id']}/cards",
        json={"title": "x", "due_date": "2031-13-45"},
        headers=headers,
    )
    assert refused.status_code == 400
