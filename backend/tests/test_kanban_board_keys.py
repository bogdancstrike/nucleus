"""Kanban boards (§18): kanban board keys."""

from __future__ import annotations

import pytest

from tests.kanban_support import BOARDS, _authenticate, _board, _card  # noqa: F401


@pytest.mark.database
def test_a_reused_board_key_does_not_collide_with_the_old_boards_cards(client, monkeypatch):
    """Found by the end-to-end suite as a 500 on the first card of a new board.

    A reference is globally unique so it can be quoted without naming the
    board. A key used to be freed when a board was deleted, so the next board
    with that name started numbering at 1 — and its first card collided with
    the deleted board's `PLAT-00001`.
    """
    headers = _authenticate(monkeypatch)
    first = _board(client, headers, name="Platform delivery")
    key = first["key"]
    original = _card(client, headers, first["id"], title="The first one")
    assert original["reference"] == f"{key}-00001"

    assert client.delete(f"{BOARDS}/{first['id']}", headers=headers).status_code == 200

    # A new board cannot take the key back at all — two boards sharing one key
    # across time would interleave their references.
    second = _board(client, headers, name="Platform delivery")
    assert second["key"] != key

    # And even asked for it directly, the numbering continues rather than
    # restarting: the old board's references are spent.
    third = _board(client, headers, name="Anything", key=key)
    assert third["key"] != key
