"""Records, transfer and work edges: bodies of the wrong shape, readers without a user, keys and references that collide."""

from __future__ import annotations

from types import SimpleNamespace
from uuid import uuid4

import pytest

from src.core.http.errors import ConflictError, NotFoundError, ValidationError
from src.services.records import explorer

ANYONE = SimpleNamespace(require=lambda *a, **k: None, can=lambda *a, **k: True, user_id=None)


class _Answers:
    """A session whose `scalar` calls answer from a queue, and `scalars` with fixed rows."""

    def __init__(self, scalar=(), rows=()):
        self.queue, self.rows = list(scalar), list(rows)

    def scalar(self, *_a, **_k):
        return self.queue.pop(0) if self.queue else None

    def scalars(self, *_a, **_k):
        return SimpleNamespace(all=lambda: self.rows, first=lambda: None)


def test_record_endpoints_refuse_a_body_that_is_not_an_object():
    from src.services.records.contracts.stage_moves import move
    from src.services.records.explorer import headlines, plans, querying

    for call in (lambda: move(None, uuid4(), [], principal=ANYONE),
                 lambda: headlines.insights(None, [], principal=ANYONE),
                 lambda: querying.run(None, [], principal=ANYONE),
                 lambda: plans.replan(None),
                 lambda: plans._plan([])):
        with pytest.raises(ValidationError, match="JSON object|no query recorded"):
            call()
    with pytest.raises(ValidationError, match="filters must be an object"):
        querying._query_args({"filters": ["status"]})
    task = explorer.resources()["task"]
    with pytest.raises(ValidationError, match="columns must be an array"):
        querying._columns("title", task)
    assert querying._json_value((1, 2)) == [1, 2]


def test_trends_need_a_declared_field():
    from src.services.records.explorer.trends import _column_of, _trend

    task = explorer.resources()["task"]
    with pytest.raises(ValidationError, match="Unknown field"):
        _column_of(None, task, "colour")
    assert _trend(None, None, task, SimpleNamespace(trend=None)) is None


def test_stars_need_a_signed_in_person():
    from src.services.records.favorites.favorite_state import favorite_ids, is_favorite_of
    from src.services.records.favorites.favorite_toggle import set_favorite

    assert is_favorite_of(None, None, resource_type="task", resource_id=uuid4()) is False
    assert favorite_ids(None, ANYONE, resource_type="task") == set()
    assert set_favorite(None, None, resource_type="task", resource_id=uuid4(), label="x", url="/x",
                        wanted=True) is False


def test_relationship_helpers_answer_empty_inputs():
    from src.models.business import Task
    from src.services.records.relationships.anchors import _rows_per_anchor
    from src.services.records.relationships.linkables import Linkable
    from src.services.records.relationships.record_links import graph

    with pytest.raises(ValidationError, match="sample must be"):
        graph(None, "task", uuid4(), principal=ANYONE, sample=0)
    assert _rows_per_anchor(None, None, None, []) == []
    assert Linkable("tasks", Task, ("nope", "title")).label_column is Task.title
    assert Linkable("tasks", Task, ("nope",)).label_column is Task.id


def test_an_import_says_why_it_cannot_run(monkeypatch):
    from src.services.transfer.imports import execution

    run = SimpleNamespace(reference="IMP-1", status="RUNNING", valid_rows=3)
    assert "being imported now" in execution._why_not(run)
    assert "cannot be run" in execution._why_not(SimpleNamespace(reference="IMP-1", status="CANCELLED"))
    monkeypatch.setattr(execution, "_unmapped_required", lambda row: [])
    assert "not been validated" in execution._why_not(SimpleNamespace(reference="IMP-1", status="DRAFT",
                                                                      valid_rows=3))


def test_a_reference_taken_in_a_race_moves_on_to_the_next_number():
    from src.services.transfer.exports.references import _reference as export_reference
    from src.services.transfer.imports.wizard import _reference as import_reference

    assert export_reference(_Answers(scalar=[None, "taken", None])).endswith("000002")
    assert import_reference(_Answers(scalar=[None, "taken", None])).endswith("000002")


def test_a_board_key_that_cannot_grow_a_suffix_is_refused(monkeypatch):
    from src.models.work.kanban import Board
    from src.services.work.kanban.board_keys import _board_key

    monkeypatch.setattr(Board.key.type, "length", 2)
    taken = ["AB", *(f"A{n}" for n in range(2, 10))]
    with pytest.raises(ConflictError, match="free board key"):
        _board_key(_Answers(rows=taken), "AB", "Alpha Beta")


def test_timeline_helpers_find_nothing_and_walk_past_seen_tasks():
    from src.services.work.task_templates.template_use import _label
    from src.services.work.timeline.downstream import _reaches, _task

    with pytest.raises(NotFoundError, match="No task with that id"):
        _task(SimpleNamespace(scalars=lambda *a, **k: SimpleNamespace(
            unique=lambda: SimpleNamespace(first=lambda: None))), uuid4())
    start, middle, other, target = uuid4(), uuid4(), uuid4(), uuid4()
    steps = iter([[middle, other], [target]])
    session = SimpleNamespace(scalars=lambda *a, **k: SimpleNamespace(all=lambda: next(steps, [])))
    assert _reaches(session, start, target) is True
    assert _label(None, "id", [], principal=ANYONE) is None
    assert _label(None, "id", ["x"], principal=SimpleNamespace(can=lambda p: False)) is None
