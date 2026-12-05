"""Kanban boards (§18): kanban lanes."""

from __future__ import annotations

import pytest

from tests.kanban_support import PREFIX, _authenticate, _board, _card, _open  # noqa: F401


@pytest.mark.database
def test_a_drop_leaves_the_positions_dense_and_unambiguous(client, monkeypatch):
    """Dense integers, rewritten on a drop.

    A float midpoint avoids the rewrite and drifts into precision nobody can
    debug; this is the property that makes the alternative unnecessary — after
    any move, every card in a lane has a distinct position and they run 0..n.
    """
    headers = _authenticate(monkeypatch)
    created = _board(client, headers)
    lanes = _open(client, headers, created["id"])["lanes"]
    backlog, selected = lanes[0]["id"], lanes[1]["id"]

    cards = [
        _card(client, headers, created["id"], title=f"Card {index}", lane_id=backlog)
        for index in range(4)
    ]
    assert [card["position"] for card in cards] == [0, 1, 2, 3]

    # The last card to the front of the same lane.
    moved = client.post(
        f"{PREFIX}/api/kanban/cards/{cards[3]['id']}/move",
        json={"lane_id": backlog, "position": 0},
        headers=headers,
    )
    assert moved.status_code == 200
    body = _open(client, headers, created["id"])
    lane = next(item for item in body["lanes"] if item["id"] == backlog)
    assert [card["title"] for card in lane["cards"]] == [
        "Card 3", "Card 0", "Card 1", "Card 2",
    ]
    assert [card["position"] for card in lane["cards"]] == [0, 1, 2, 3]

    # And into another lane: the lane it left closes its gap.
    client.post(
        f"{PREFIX}/api/kanban/cards/{cards[0]['id']}/move",
        json={"lane_id": selected, "position": 0},
        headers=headers,
    )
    body = _open(client, headers, created["id"])
    for lane in body["lanes"]:
        positions = [card["position"] for card in lane["cards"]]
        assert positions == list(range(len(positions))), lane["name"]


@pytest.mark.database
def test_arriving_in_the_done_lane_completes_a_card_and_leaving_undoes_it(client, monkeypatch):
    """A board whose `completed_at` disagreed with its columns would report a
    different number from the one on screen."""
    headers = _authenticate(monkeypatch)
    created = _board(client, headers)
    lanes = _open(client, headers, created["id"])["lanes"]
    done = next(lane for lane in lanes if lane["is_done"])
    card = _card(client, headers, created["id"])

    finished = client.post(
        f"{PREFIX}/api/kanban/cards/{card['id']}/move",
        json={"lane_id": done["id"], "position": 0},
        headers=headers,
    ).get_json()
    assert finished["completed_at"] is not None

    reopened = client.post(
        f"{PREFIX}/api/kanban/cards/{card['id']}/move",
        json={"lane_id": lanes[0]["id"], "position": 0},
        headers=headers,
    ).get_json()
    assert reopened["completed_at"] is None


@pytest.mark.database
def test_deleting_a_lane_moves_its_cards_rather_than_losing_them(client, monkeypatch):
    """Losing somebody's work to a column they were tidying up is the single
    worst thing a board can do."""
    headers = _authenticate(monkeypatch)
    created = _board(client, headers)
    lanes = _open(client, headers, created["id"])["lanes"]
    doomed = lanes[2]
    cards = [
        _card(client, headers, created["id"], title=f"Kept {index}", lane_id=doomed["id"])
        for index in range(3)
    ]

    removed = client.delete(f"{PREFIX}/api/kanban/lanes/{doomed['id']}", headers=headers)
    assert removed.status_code == 200
    answer = removed.get_json()
    assert answer["moved"] == 3
    # Named, so a reader can be told where their work went.
    assert answer["moved_to"]["name"] == lanes[1]["name"]

    body = _open(client, headers, created["id"])
    assert doomed["id"] not in {lane["id"] for lane in body["lanes"]}
    survivors = {
        card["title"] for lane in body["lanes"] for card in lane["cards"]
    }
    assert {card["title"] for card in cards} <= survivors
    # And nothing is stranded: `unplaced` is for a lane deleted under
    # somebody's feet, not for the ordinary path.
    assert body["unplaced"] == []
