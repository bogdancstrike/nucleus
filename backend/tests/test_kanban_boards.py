"""Kanban boards (§18): kanban boards."""

from __future__ import annotations

import pytest

from tests.kanban_support import BOARDS, _authenticate, _board, _card, _open  # noqa: F401


def test_the_board_endpoints_need_a_bearer_token(client):
    assert client.get(BOARDS).status_code == 401
    assert client.post(BOARDS, json={"name": "x"}).status_code == 401


def test_the_hierarchy_rule_lives_in_one_place():
    """Every kind's children are declared once, and the rule is total.

    Three copies of "can this be dropped on that" is how a board ends up with
    an epic inside a task — and the check happens on create, on re-parent and
    when a parent is deleted.
    """
    from src.services.work.kanban import KINDS, PARENT_OF

    assert set(PARENT_OF) == set(KINDS)
    # Every child named is itself a kind: a rule that permits a child nothing
    # can be is a rule with a typo in it.
    for parent, children in PARENT_OF.items():
        for child in children:
            assert child in PARENT_OF, f"{parent} may hold {child}, which is not a kind"
    # And nothing holds an epic, which is what makes the tree finite.
    assert not [parent for parent, children in PARENT_OF.items() if "EPIC" in children]


@pytest.mark.database
def test_a_new_board_arrives_with_lanes(client, monkeypatch):
    """A board created empty is a board whose first action is administration."""
    from src.services.work.kanban import STARTER_LANES

    headers = _authenticate(monkeypatch)
    created = _board(client, headers, name="Delivery")
    body = _open(client, headers, created["id"])

    assert [lane["name"] for lane in body["lanes"]] == [name for name, _ in STARTER_LANES]
    assert [lane["position"] for lane in body["lanes"]] == list(range(len(STARTER_LANES)))
    # Exactly one lane means finished: two would be two answers to "how much
    # have we shipped".
    assert sum(1 for lane in body["lanes"] if lane["is_done"]) == 1


@pytest.mark.database
def test_the_board_key_prefixes_every_reference(client, monkeypatch):
    """`PLAT-00042` is quotable without naming the board."""
    headers = _authenticate(monkeypatch)
    created = _board(client, headers, name="Platform delivery")
    key = created["key"]
    # Derived from the name — the initials — rather than asserted as a literal:
    # keys are deduplicated across boards, so "PD" being taken by another
    # board is the *designed* behaviour and a test that demanded it would be
    # asserting that nobody else has ever made a board called anything with
    # those initials.
    assert key.startswith("PD")

    first = _card(client, headers, created["id"], title="One")
    second = _card(client, headers, created["id"], title="Two")
    # Padded, which is what keeps `MAX(reference)` a valid way to find the
    # highest one — one index scan rather than a parse of every row.
    assert first["reference"] == f"{key}-00001"
    assert second["reference"] == f"{key}-00002"


@pytest.mark.database
def test_a_hundredth_board_with_the_same_initials_can_still_be_created(client, monkeypatch):
    """The uniquifying suffix is bounded by the column, not by two digits.

    A key is never freed — not even by deleting the board, because the card
    references of the two would interleave — so the ceiling on one derived key
    is cumulative over the installation's whole life. The earlier version tried
    `KEY2` … `KEY99` and then refused, which is 98 boards, ever. The end-to-end
    suite makes a board with the same name on every run and reached exactly
    that: `EBS99` existed, and every later run could not create a board at all.
    The failure a reader saw was a modal that stayed open.
    """
    from src.core.data.db import session_scope
    from src.models.work.kanban import Board

    headers = _authenticate(monkeypatch)
    # The whole space the old bound allowed, filled directly: going through the
    # endpoint a hundred times would assert the same thing in ninety seconds.
    stem = "ZZZ"
    with session_scope() as session:
        session.add(Board(name="Taken", key=stem, scope="PRIVATE"))
        for number in range(2, 100):
            session.add(
                Board(name=f"Taken {number}", key=f"{stem}{number}", scope="PRIVATE")
            )

    created = _board(client, headers, name="Zulu Zebra Zoo")
    # A third digit rather than a refusal, and short enough to store.
    assert created["key"] == f"{stem}100"
    assert len(created["key"]) <= Board.key.type.length

    # And it numbers its own cards from one, under its own key.
    assert _card(client, headers, created["id"], title="One")["reference"] == f"{stem}100-00001"
