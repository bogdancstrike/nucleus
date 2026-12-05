"""Kanban boards (§18). — lane counts — kanban lane counts."""

from __future__ import annotations

import pytest

from tests.kanban_support import BOARDS, PREFIX, _authenticate, _board, _card, _open  # noqa: F401


@pytest.mark.database
def test_the_lane_counts_are_the_whole_match_not_the_slice(client, monkeypatch):
    """"In progress (12)" must mean twelve of the cards this reader asked
    about, not twelve of the ones that fitted on screen (§71)."""
    headers = _authenticate(monkeypatch)
    created = _board(client, headers)
    lanes = _open(client, headers, created["id"])["lanes"]
    lane = lanes[0]

    for index in range(3):
        _card(
            client, headers, created["id"], title=f"Filter me {index}",
            lane_id=lane["id"], labels=["backend"] if index else [],
        )

    narrowed = client.get(
        f"{BOARDS}/{created['id']}?label=backend", headers=headers
    ).get_json()
    counted = next(item for item in narrowed["lanes"] if item["id"] == lane["id"])
    assert counted["total"] == 2
    assert len(counted["cards"]) == 2
    # And the filter menu offers what is on the board rather than a text box
    # that matches nothing.
    assert "backend" in narrowed["labels"]


@pytest.mark.database
def test_a_colleague_reads_a_shared_board_and_cannot_rearrange_it(client, monkeypatch):
    """§5: shared means readable, and only the owner writes."""
    owner = _authenticate(monkeypatch)
    created = _board(client, owner, name="Shared plan", scope="PUBLIC")
    lane = _open(client, owner, created["id"])["lanes"][0]
    card = _card(client, owner, created["id"], lane_id=lane["id"])

    colleague = _authenticate(monkeypatch, "manager", "manager")
    readable = client.get(f"{BOARDS}/{created['id']}", headers=colleague)
    assert readable.status_code == 200
    assert readable.get_json()["board"]["can_edit"] is False

    refused = client.post(
        f"{PREFIX}/api/kanban/cards/{card['id']}/move",
        json={"lane_id": lane["id"], "position": 0},
        headers=colleague,
    )
    assert refused.status_code == 403


@pytest.mark.database
def test_a_private_board_is_invisible_to_everybody_else(client, monkeypatch):
    owner = _authenticate(monkeypatch)
    created = _board(client, owner, name="Mine alone", scope="PRIVATE")

    colleague = _authenticate(monkeypatch, "manager", "manager")
    listed = client.get(BOARDS, headers=colleague).get_json()
    assert created["id"] not in {item["id"] for item in listed["items"]}
    # 404 rather than 403: saying a board exists but is not yours is itself a
    # disclosure about who is working on what.
    assert client.get(f"{BOARDS}/{created['id']}", headers=colleague).status_code == 404


@pytest.mark.database
def test_a_move_is_on_the_cards_own_history(client, monkeypatch):
    """A board without a trail is a board where nobody can say who moved it."""
    headers = _authenticate(monkeypatch)
    created = _board(client, headers)
    lanes = _open(client, headers, created["id"])["lanes"]
    card = _card(client, headers, created["id"])

    client.post(
        f"{PREFIX}/api/kanban/cards/{card['id']}/move",
        json={"lane_id": lanes[2]["id"], "position": 0},
        headers=headers,
    )

    trail = client.get(
        f"{PREFIX}/api/audit/timeline?resource_type=kanban_card&resource_id={card['id']}",
        headers=headers,
    ).get_json()
    actions = [item["action"] for item in trail["items"]]
    assert "STATUS_CHANGE" in actions
    assert "CREATE" in actions
