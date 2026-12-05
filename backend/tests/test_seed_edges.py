"""Seed edges: the command's verdicts, randomness helpers, repairs that find something to mend."""

from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace

import pytest
from sqlalchemy.exc import DBAPIError

from src.seed import runner
from src.seed.runner.repairs.automation_shapes import _derived_condition, _repaired_action
from src.seed.support.rng import Rng
from tests.patching import patch_package

ANCHOR = datetime(2026, 6, 1, tzinfo=timezone.utc)


def test_shuffling_keeps_every_item_and_a_spread_sums_exactly():
    rng = Rng(7, ANCHOR)
    assert sorted(rng.shuffled(range(10))) == list(range(10))
    parts = rng.spread(100, 4)
    assert len(parts) == 4 and sum(parts) == 100
    assert rng.spread(5, 0) == []


def test_time_draws_never_go_backwards_or_into_the_future():
    from datetime import timedelta

    rng = Rng(7, ANCHOR)
    assert rng.between(ANCHOR, ANCHOR - timedelta(days=1)) == ANCHOR
    assert rng.past_business_hour(ANCHOR + timedelta(days=2)) <= ANCHOR


def test_a_resource_with_no_state_to_watch_derives_no_condition():
    fields = SimpleNamespace(by_name={})
    assert _derived_condition(SimpleNamespace(status_field="", fields=fields)) is None


def test_a_webhook_action_keeps_a_web_address_and_drops_anything_else():
    assert _repaired_action({"kind": "WEBHOOK", "url": "ftp://example.test"}) is None
    kept = _repaired_action({"kind": "WEBHOOK", "url": "https://example.test/hook"})
    assert kept is not None and kept["url"] == "https://example.test/hook"


def test_a_board_with_an_empty_lane_borrows_a_task_from_the_fullest():
    from src.core import vocabulary
    from src.seed.business.tasks import _cover_every_task_status

    statuses = list(vocabulary.TASK_STATUS)
    tasks = [SimpleNamespace(status="DONE", started_at=ANCHOR, completed_at=ANCHOR, created_at=ANCHOR)
             for _ in range(len(statuses) + 2)]
    world = SimpleNamespace(tasks=tasks, anchor=ANCHOR)
    _cover_every_task_status(world, Rng(3, ANCHOR))
    assert {task.status for task in tasks} == set(statuses)
    for task in tasks:
        if task.status != "DONE":
            assert task.completed_at is None
        if task.status == "NEW":
            assert task.started_at is None


def test_tasks_need_projects_to_belong_to():
    from src.seed.business.tasks import _tasks

    world = SimpleNamespace(rng=Rng(1, ANCHOR), projects=[], tasks=[])
    assert _tasks(world) is None and world.tasks == []


@pytest.mark.database
def test_a_check_that_finds_the_schema_behind_but_the_rows_fine_says_to_sync(monkeypatch, capsys):
    from src.seed.__main__ import main

    patch_package(monkeypatch, runner, "schema_drift", lambda engine: ["tasks.colour"])
    patch_package(monkeypatch, runner, "verify", lambda session: [])
    assert main(["--check"]) == 1
    assert "--sync-schema" in capsys.readouterr().out


@pytest.mark.database
def test_a_check_whose_queries_fail_on_a_current_schema_is_a_real_error(monkeypatch):
    from src.seed.__main__ import main

    def broken(session):
        raise DBAPIError("select", {}, Exception("boom"))

    patch_package(monkeypatch, runner, "schema_drift", lambda engine: [])
    patch_package(monkeypatch, runner, "verify", broken)
    with pytest.raises(DBAPIError):
        main(["--check"])


@pytest.mark.database
def test_a_seed_that_writes_inconsistent_rows_says_so_and_fails(monkeypatch, capsys):
    from src.seed.__main__ import main

    for name in ("bootstrap_schema", "sync_files", "sync_exports", "sync_imports", "sync_sessions", "sync_favorites"):
        patch_package(monkeypatch, runner, name, lambda *a, **k: None)
    patch_package(monkeypatch, runner, "is_seeded", lambda session: False)
    patch_package(monkeypatch, runner, "run", lambda session, **k: {"tasks": 1})
    patch_package(monkeypatch, runner, "verify", lambda session: ["a task without a project"])
    assert main(["--scale", "small"]) == 1
    assert "a task without a project" in capsys.readouterr().err


def test_schema_sync_warns_about_drift_it_cannot_add(monkeypatch):
    from src.seed.runner import schema

    monkeypatch.setattr(schema, "schema_drift", lambda engine: ["orders.kind: type differs"])
    import src.models as models

    monkeypatch.setattr(models.Base.metadata, "create_all", lambda engine: None)
    monkeypatch.setattr(schema, "stamp_head", lambda engine: None)
    schema.bootstrap_schema(object())
