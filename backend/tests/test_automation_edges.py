"""Automation edges: test runs that cannot start, sample search, the scheduler's catch-up, messages to nobody."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from src.core.data.db import session_scope
from src.core.http.errors import ValidationError
from src.services.automation.graph.execution import preview, scheduler
from src.services.automation.workflows.messages import _email, _notify
from tests.automation_graph_support import RULES, _auth, _create, _graph, _task, _tree

pytestmark = pytest.mark.database

NOBODY = {"recipients": {"user_ids": [], "role": "", "owner": False}}
MATCH = SimpleNamespace(id="1", label="TSK-1", path="/tasks/1", values={}, owner_id=None, row=None)


def test_samples_search_the_trigger_dataset_by_title(client, monkeypatch):
    headers = _auth(monkeypatch)
    rule = _create(client, headers, _graph())
    _task(client, headers, title="Unmistakable sample title")
    answer = client.get(f"{RULES}/{rule['id']}/samples?q=Unmistakable", headers=headers)
    assert answer.status_code == 200, answer.get_json()
    assert any("Unmistakable" in item["label"] for item in answer.get_json()["items"])


def test_a_test_run_needs_a_trigger_and_reports_a_refusal_as_its_error(client, monkeypatch):
    headers = _auth(monkeypatch)
    rule = _create(client, headers, _graph())
    task = _task(client, headers)

    def refuse(*_a, **_k):
        raise ValidationError("that action cannot run on this record")

    monkeypatch.setattr(preview, "_walk", refuse)
    answer = client.post(f"{RULES}/{rule['id']}/test", json={"record_id": task["id"]}, headers=headers)
    assert answer.status_code == 200 and answer.get_json()["error"] == "that action cannot run on this record"

    monkeypatch.setattr(preview, "trigger_of", lambda graph: None)
    answer = client.post(f"{RULES}/{rule['id']}/test", json={"record_id": task["id"]}, headers=headers)
    assert answer.status_code == 400


def test_a_scheduled_workflow_with_a_broken_cron_is_skipped(client, monkeypatch):
    headers = _auth(monkeypatch)
    graph = _graph("SCHEDULE", extra={"schedule": "* * * * *"})
    graph["nodes"].insert(1, {"id": "c", "type": "condition", "data": {"tree": _tree("reference", ("NONE-SUCH",))}})
    graph["edges"] = [{"source": "t", "port": "out", "target": "c"}, {"source": "c", "port": "out", "target": "a0"}]
    _create(client, headers, graph)
    monkeypatch.setattr(scheduler, "_cron", lambda expression: (_ for _ in ()).throw(ValidationError("bad")))
    with session_scope() as session:
        assert scheduler.run_due(session)["scheduled"] == 0


def test_the_catch_up_runs_at_most_once_a_minute_outside_tests(monkeypatch):
    from src.config import Config
    from src.core.runtime import background

    spawned = []
    monkeypatch.setattr(Config, "ENVIRONMENT", "production")
    monkeypatch.setattr(background, "spawn", lambda work, name: spawned.append(name))
    monkeypatch.setattr(scheduler, "_LAST_CATCH_UP", [0.0])
    assert scheduler.catch_up() is True
    assert scheduler.catch_up() is False
    assert spawned == ["automation-scheduler"]


def test_a_message_to_nobody_or_from_a_missing_template_is_refused(app):
    from tests.personas import principal

    rule = SimpleNamespace(id=None, name="Rule", owner_id=None)
    with session_scope() as session:
        with pytest.raises(ValidationError, match="names nobody"):
            _notify(session, rule=rule, match=MATCH, config=NOBODY)
        with pytest.raises(ValidationError, match="names nobody"):
            _email(session, rule=rule, match=MATCH, config=NOBODY)
        me = principal(app, "admin").user_id
        with pytest.raises(ValidationError, match="no email template"):
            _email(session, rule=rule, match=MATCH,
                   config={"recipients": {"user_ids": [str(me)]}, "template": "NO-SUCH-TEMPLATE"})
