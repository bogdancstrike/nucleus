"""The AI assistant (§41–46): conversations, streamed turns, Data-mode tools,: assistant data mode values and fallback."""

from __future__ import annotations

import json

import pytest
from sqlalchemy import select

from src.core import llm
from src.core.utils.clock import now
from tests.assistant_support import (  # noqa: F401
    BASE,
    _auth,
    _fake_model,
    _principal,
    _script,
)


@pytest.mark.database
def test_auto_dataset_fallback_and_errors(client, monkeypatch):
    h = _auth(monkeypatch)
    _script(json.dumps({"resource_type": "project", "tree": {"type": "rule", "properties": {
        "field": "status", "operator": "eq", "value": ["anything-not-a-choice"]}}}))
    body = client.post(f"{BASE}/filters", json={"resource_type": "auto", "question": "critical tickets assigned to me, overdue"},
                       headers=h).get_json()
    # The model's only rule was unusable, so the words are used instead — on the dataset it chose.
    assert body["resource_type"] == "project" and body["source"] == "fallback"

    # No model (the fake answers {}): the words alone.
    body = client.post(f"{BASE}/filters", json={"resource_type": "ticket",
                                                "question": "my open critical tickets that are overdue"},
                       headers=h).get_json()
    fields = {r["properties"]["field"] for r in body["tree"]["children1"].values()}
    assert {"status", "priority", "assignee_id", "due_at"} <= fields and body["source"] == "fallback"

    def down(messages, tools):
        raise llm.LlmError("LLM_UNAVAILABLE", "x", retryable=True)

    _script(down)
    assert client.post(f"{BASE}/filters", json={"resource_type": "task", "question": "done tasks"},
                       headers=h).get_json()["source"] == "fallback"

    def refused(messages, tools):
        raise llm.LlmError("LLM_INVALID_REQUEST", "x")

    _script(refused)
    assert client.post(f"{BASE}/filters", json={"resource_type": "task", "question": "x"}, headers=h).status_code == 503
    assert client.post(f"{BASE}/filters", json={"resource_type": "task", "question": " "}, headers=h).status_code == 400
    assert client.post(f"{BASE}/filters", json={"resource_type": "task", "question": "x" * 700},
                       headers=h).status_code == 400
    assert client.post(f"{BASE}/filters", json={"resource_type": "unicorn", "question": "x"},
                       headers=h).status_code == 400
    assert client.post(f"{BASE}/filters", json=[1], headers=h).status_code == 400


@pytest.mark.database
def test_values_resolve_names_and_dates():
    from src.core.data.db import session_scope
    from src.services.ai import filters as f
    from src.services.records.explorer import resources

    admin = _principal()
    today = now()
    task = resources()["task"]
    with session_scope() as session:
        from src.models.business import Project
        from src.models.identity import User

        person = session.scalars(select(User).where(User.username == "manager")).one()
        project = session.scalars(select(Project).limit(1)).one()
        spec = task.fields.by_name["assignee_id"]
        assert f.coerce_values(session, spec, "eq", [person.full_name.split()[0]], principal=admin, today=today)
        assert str(project.id) in f.coerce_values(session, task.fields.by_name["project_id"], "in", [project.name],
                                                  principal=admin, today=today)[0]
        assert f.coerce_values(session, spec, "eq", ["Nobody Like This Name"], principal=admin, today=today) is None
        assert f.coerce_values(session, spec, "empty", None, principal=admin, today=today) == []
        tree, notes = f.normalise({"type": "rule", "properties": {"field": "due_date", "operator": "between",
                                                                  "value": ["2026-01-05"]}}, task,
                                  session=session, principal=admin)
        rule = next(iter(tree["children1"].values()))
        assert rule["properties"]["operator"] == "greater_or_equal" and rule["properties"]["value"] == ["2026-01-05 00:00:00"]
        tree, notes = f.normalise("garbage", task, session=session, principal=admin)
        assert tree["children1"] == {}
        tree, notes = f.normalise({"type": "rule", "properties": {"field": "status", "operator": "wobble",
                                                                  "value": ["NEW"]}}, task, session=session,
                                  principal=admin)
        assert tree["children1"] == {} and notes


def test_value_helpers():
    from datetime import UTC, datetime

    from src.services.ai import filters as f

    today = datetime(2026, 11, 12, 15, 30, tzinfo=UTC)
    assert f._moment("today", today=today) == "2026-11-12 00:00:00"
    assert f._moment("now", today=today) == "2026-11-12 15:30:00"
    assert f._moment("tomorrow", today=today).startswith("2026-11-13")
    assert f._moment("yesterday", today=today).startswith("2026-11-11")
    assert f._moment("-2w", today=today).startswith("2026-10-29")
    assert f._moment("@today+1m", today=today).startswith("2026-12-12")
    assert f._moment("2026-03-04T10:00:00Z", today=today) == "2026-03-04 10:00:00"
    assert f._moment("2026-03-04 10:00", today=today) == "2026-03-04 10:00:00"
    assert f._moment("whenever", today=today) is None
    assert f._choice("in progress", ("NEW", "IN_PROGRESS")) == "IN_PROGRESS"
    assert f._choice("IN_PROGRES", ("NEW", "IN_PROGRESS")) == "IN_PROGRESS"
    assert f._choice("zzz", ("NEW",)) is None and f._choice("x", ()) == "x"
    assert f._boolean("no") is False and f._boolean(True) is True and f._boolean("maybe") is None
    assert f._number("1,200") == 1200 and f._number("2.5") == 2.5 and f._number("x") is None
    assert f._flat("a, b") == ["a", "b"] and f._flat(None) == [] and f._flat([["a"], None, ""]) == ["a"]
    assert f._flat("2026-01-01, 2026-02-01") == ["2026-01-01, 2026-02-01"]
