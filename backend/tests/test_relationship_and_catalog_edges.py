"""Relationship pictures, the dataset catalogue and the import runner at their edges."""

from __future__ import annotations

from collections import namedtuple
from contextlib import contextmanager
from datetime import timedelta
from types import SimpleNamespace
from uuid import uuid4

import pytest

from src.core.utils import clock
from src.core.data.db import session_scope
from src.core.http.errors import ValidationError
from src.models.business import Task
from src.models.work.planning import TaskDependency, TaskWatcher
from src.services.records.relationships.linkables import Linkable

Counted = namedtuple("Counted", "target_id total")


class _Fake:
    """`execute` answers from a queue of row lists; `scalars` finds nothing."""

    def __init__(self, *answers):
        self.answers = list(answers)

    def execute(self, *_a, **_k):
        rows = self.answers.pop(0) if self.answers else []
        return SimpleNamespace(all=lambda: rows)

    def scalars(self, *_a, **_k):
        empty = SimpleNamespace(all=lambda: [])
        return SimpleNamespace(all=lambda: [], unique=lambda: empty)


def test_hubs_skip_unknown_ends_missing_relations_and_vanished_targets():
    from src.services.records.relationships.hubs import _hubs

    tasks = Linkable("tasks", Task, ("title",), "task")
    links = Linkable("task_dependencies", TaskDependency, ("id",))
    edge = {"label": "Parent", "source_label": "Tasks"}
    edges = [
        {**edge, "source": "nowhere", "target": "task", "relation": "parent_id"},
        {**edge, "source": "task", "target": "task", "relation": "no_such_column"},
        {**edge, "source": "task_dependencies", "target": "task", "relation": "predecessor_id"},
        {**edge, "source": "task", "target": "task", "relation": "parent_id"},
    ]
    session = _Fake([], [Counted(uuid4(), 3)])
    assert _hubs(session, edges, {"tasks": tasks, "task_dependencies": links}) == []


def test_anchors_fall_back_to_the_newest_rows_and_to_people_when_nothing_else_points():
    from src.services.records.relationships.anchors import _anchor_records, _anchors_by_shared_parent

    links = Linkable("task_dependencies", TaskDependency, ("id",))
    inbound = [(links, "predecessor_id", TaskDependency.predecessor_id)]
    assert _anchor_records(_Fake(), SimpleNamespace(model=TaskDependency), inbound, 3) == []

    to_people = SimpleNamespace(parent=SimpleNamespace(name="user_id"),
                                column=SimpleNamespace(table=SimpleNamespace(name="users")))

    class OnlyPeople:
        __table__ = SimpleNamespace(foreign_keys=[to_people])
        id = TaskWatcher.task_id
        user_id = TaskWatcher.user_id

    assert _anchors_by_shared_parent(_Fake([(uuid4(), 2)]), SimpleNamespace(model=OnlyPeople), 3) == []


def test_catalogue_edges_a_hidden_dataset_untagged_fields_and_a_table_without_updates(app):
    from src.services.records.catalog.datasets import _profile, dataset
    from src.services.records.explorer.common import common_fields
    from src.services.records.explorer.offering import catalogue
    from tests.personas import principal

    assert catalogue(None, principal=SimpleNamespace(can=lambda permission: False))["items"] == []
    assert "tags" not in {spec.name for spec in common_fields(TaskDependency)}
    with session_scope() as session:
        assert dataset(session, "task", principal=principal(app, "admin"))["key"] == "task"
        watchers = SimpleNamespace(model=TaskWatcher, key="watchers", label="Watchers", description="",
                                   permission="records.view", default_sort="", default_columns=(),
                                   fields=SimpleNamespace(fields=[], searchable=[], facets=[]))
        profile = _profile(session, watchers)
        assert profile["record_count"] >= 0 and profile["updated_at"] is None


def _runner(monkeypatch, *rows):
    from src.services.transfer.imports import import_run

    queue = list(rows)
    session = SimpleNamespace(get=lambda model, key: queue.pop(0) if queue else None)

    @contextmanager
    def scope():
        yield session

    monkeypatch.setattr(import_run, "session_scope", scope)
    return import_run


def test_an_import_that_is_not_running_is_left_and_a_vanished_dataset_fails_loudly(monkeypatch):
    runner = _runner(monkeypatch, SimpleNamespace(status="DRAFT"))
    assert runner.run(uuid4(), None) is None
    runner = _runner(monkeypatch, SimpleNamespace(status="RUNNING", target_entity="unicorn"))
    with pytest.raises(ValidationError, match="no longer a dataset"):
        runner.run(uuid4(), None)


def test_blank_staged_rows_are_not_imported(monkeypatch):
    from src.services.records import writes

    seen = []
    row = SimpleNamespace(status="RUNNING", target_entity="task", column_mapping={"Title": "title"}, errors=[],
                          staged_rows=[{"Title": "  "}, {"Title": "Real"}])
    runner = _runner(monkeypatch, row)
    monkeypatch.setattr(writes, "create_many", lambda session, key, payloads, **k: seen.extend(payloads) or 1 / 0)
    with pytest.raises(ZeroDivisionError):
        runner.run(uuid4(), None)
    assert seen == [{"title": "Real"}]


@pytest.mark.database
def test_moving_a_task_before_its_predecessor_ends_is_reported(client, monkeypatch):
    from tests.personas import PREFIX, sign_in

    headers = sign_in(monkeypatch, "admin")
    today = clock.now().date()

    def task(title, start, due):
        made = client.post(f"{PREFIX}/api/records/task", headers=headers, json={
            "title": title, "start_date": start.isoformat(), "due_date": due.isoformat()})
        return made.get_json()["id"]

    first = task("Edge first", today, today + timedelta(days=4))
    then = task("Edge then", today + timedelta(days=5), today + timedelta(days=7))
    client.post(f"{PREFIX}/api/work/dependencies", headers=headers, json={"predecessor_id": first, "successor_id": then})
    moved = client.post(f"{PREFIX}/api/tasks/{then}/schedule", headers=headers,
                        json={"start_date": (today + timedelta(days=1)).isoformat()})
    assert moved.status_code == 200
    assert [item["side"] if "side" in item else item.get("role") for item in moved.get_json()["violations"]]
