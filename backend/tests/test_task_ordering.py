"""The task board's hand-made order (§18): `POST /api/tasks/<id>/place` — task ordering."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from tests.task_ordering_support import (  # noqa: F401
    LANE,
    PREFIX,
    _authenticate,
    _lane,
    _place,
    _ranks,
    _task,
)

pytestmark = pytest.mark.database


def test_a_card_lands_between_the_cards_it_was_dropped_between(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    a, b, c = (_task(client, headers, f"Ordering {name}")["id"] for name in "ABC")
    ids = {a, b, c}

    # Into the lane: A at the top, B directly after A, C above A.
    first = _place(client, headers, a, status=LANE, after_id=None, before_id=None)
    assert first.status_code == 200, first.get_data(as_text=True)
    assert first.get_json()["status"] == LANE
    assert _place(client, headers, b, status=LANE, after_id=a, before_id=None).status_code == 200
    assert _place(client, headers, c, status=LANE, after_id=None, before_id=a).status_code == 200
    assert _lane(client, headers, ids) == [c, a, b]

    # Reordered within the lane: B between C and A — and only B was written.
    before = _ranks(ids)
    moved = _place(client, headers, b, status=LANE, after_id=c, before_id=a)
    assert moved.status_code == 200
    after = _ranks(ids)
    assert after[a] == before[a] and after[c] == before[c]
    assert before[c] < after[b] < before[a]
    assert _lane(client, headers, ids) == [c, b, a]


def test_after_a_card_means_directly_after_it_not_the_end_of_the_lane(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    a, b, c = (_task(client, headers, f"Adjacent {name}")["id"] for name in "ABC")
    ids = {a, b, c}
    _place(client, headers, a, status=LANE)
    _place(client, headers, b, status=LANE, after_id=a)
    # The client saw A as the last card on screen; B was below, out of view.
    _place(client, headers, c, status=LANE, after_id=a, before_id=None)
    assert _lane(client, headers, ids) == [a, c, b]


def test_a_lane_with_no_room_left_is_renumbered_rather_than_refused(client, monkeypatch):
    from src.core.data.db import session_scope
    from src.models.business import Task

    headers = _authenticate(monkeypatch)
    a, b, c = (_task(client, headers, f"Crowded {name}")["id"] for name in "ABC")
    _place(client, headers, a, status=LANE)
    _place(client, headers, c, status=LANE, after_id=a)
    _place(client, headers, b, status=LANE)

    # Two neighbours with nothing between them.
    with session_scope() as session:
        rows = {str(row.id): row for row in session.scalars(select(Task).where(Task.id.in_([a, c])))}
        rows[c].board_position = rows[a].board_position + 1e-9

    placed = _place(client, headers, b, status=LANE, after_id=a, before_id=c)
    assert placed.status_code == 200, placed.get_data(as_text=True)
    ranks = _ranks({a, b, c})
    assert ranks[a] < ranks[b] < ranks[c]


def test_a_move_between_lanes_is_a_status_change_on_the_record(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    task = _task(client, headers, "Lane change")
    assert _place(client, headers, task["id"], status="ASSIGNED").status_code == 200
    record = client.get(f"{PREFIX}/api/records/task/{task['id']}", headers=headers).get_json()
    values = record.get("values", record)
    assert values["status"] == "ASSIGNED"


def test_the_write_is_refused_for_the_reasons_every_record_write_is(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    task = _task(client, headers, "Refusals")

    itself = _place(client, headers, task["id"], status=LANE, after_id=task["id"])
    assert itself.status_code == 400

    stale = _place(
        client, headers, task["id"], status=LANE, expected_updated_at="2001-01-01T00:00:00Z"
    )
    assert stale.status_code == 409

    unknown = _place(client, headers, "00000000-0000-0000-0000-000000000000", status=LANE)
    assert unknown.status_code == 404

    bad_status = _place(client, headers, task["id"], status="NOT_A_STATUS")
    assert bad_status.status_code == 400

    reader = _authenticate(monkeypatch, "analyst", "analyst")
    refused = _place(client, reader, task["id"], status=LANE)
    assert refused.status_code == 403
