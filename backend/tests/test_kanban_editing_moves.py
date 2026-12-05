"""Kanban boards (§18): the edits the drag-and-drop tests do not reach: kanban editing moves."""

from __future__ import annotations

import pytest

from tests.kanban_editing_support import (  # noqa: F401
    API,
    BOARDS,
    _authenticate,
    _board,
    _card,
    _me,
    _open,
    _titles,
)

pytestmark = pytest.mark.database


def test_a_move_needs_an_integer_position(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    board = _board(client, headers)
    card = _card(client, headers, board["id"])
    response = client.post(
        f"{API}/cards/{card['id']}/move", json={"position": "top"}, headers=headers
    )
    assert response.status_code == 400


def test_a_board_narrows_by_assignee_label_kind_and_words(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    board = _board(client, headers)
    me = _me(client, headers)
    _card(client, headers, board["id"], title="Mine labelled", assignee_id=me, labels=["ux"])
    _card(client, headers, board["id"], title="A bug nobody owns", kind="BUG")
    _card(client, headers, board["id"], title="Plain", description="needle in here")

    assert _titles(_open(client, headers, board["id"], assignee_id=me)) == {"Mine labelled"}
    assert _titles(_open(client, headers, board["id"], label="ux")) == {"Mine labelled"}
    assert _titles(_open(client, headers, board["id"], kind="bug")) == {"A bug nobody owns"}
    assert _titles(_open(client, headers, board["id"], q="needle")) == {"Plain"}
    bad = client.get(f"{BOARDS}/{board['id']}", query_string={"kind": "SAGA"}, headers=headers)
    assert bad.status_code == 400


def test_unknown_lanes_and_cards_are_not_found(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    missing = "00000000-0000-0000-0000-000000000000"
    assert client.put(f"{API}/lanes/{missing}", json={}, headers=headers).status_code == 404
    assert client.get(f"{API}/cards/{missing}", headers=headers).status_code == 404
    assert client.get(f"{BOARDS}/{missing}", headers=headers).status_code == 404
    assert client.get(f"{BOARDS}/not-a-uuid", headers=headers).status_code in (400, 404)


def test_a_colleague_cannot_edit_a_board_they_can_read(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    board = _board(client, headers, scope="PUBLIC", name="Shared for reading")
    lane = _open(client, headers, board["id"])["lanes"][0]
    card = _card(client, headers, board["id"])

    reader = _authenticate(monkeypatch, "manager", "manager")
    assert client.get(f"{BOARDS}/{board['id']}", headers=reader).status_code == 200
    assert client.get(f"{API}/cards/{card['id']}", headers=reader).get_json()["can_edit"] is False
    for response in (
        client.put(f"{BOARDS}/{board['id']}", json={"name": "Mine now"}, headers=reader),
        client.delete(f"{BOARDS}/{board['id']}", headers=reader),
        client.put(f"{API}/lanes/{lane['id']}", json={"name": "x"}, headers=reader),
        client.put(f"{API}/cards/{card['id']}", json={"title": "x"}, headers=reader),
    ):
        assert response.status_code == 403, response.get_data(as_text=True)
