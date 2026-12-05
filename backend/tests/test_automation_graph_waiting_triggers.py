"""Workflows as node graphs (§49): the canvas's definition, validation and engine: automation graph waiting triggers."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from src.core.data.db import session_scope
from src.core.http.errors import NotFoundError
from src.services.automation import graph as graphs
from tests.automation_graph_support import RULES, _auth, _create, _graph, pytestmark_db  # noqa: F401


@pytestmark_db
def test_evaluation_of_a_graph_without_a_trigger_is_a_failed_run(client, monkeypatch):
    from src.models.platform.automation_graphs import AutomationGraph
    from src.models.platform import AlertRule

    headers = _auth(monkeypatch)
    rule = _create(client, headers, _graph())
    with session_scope() as session:
        row = session.scalar(select(AutomationGraph).where(AutomationGraph.rule_id == rule["id"]))
        row.published = {"nodes": [], "edges": []}
    with session_scope() as session:
        answer = graphs.evaluate(session, session.get(AlertRule, rule["id"]), principal=None, dry_run=True)
    assert answer["error"] == "This workflow has no trigger."


@pytestmark_db
def test_missing_rules_and_records_are_not_found(client, monkeypatch):
    headers = _auth(monkeypatch)
    missing = "11111111-1111-1111-1111-111111111111"
    assert client.get(f"{RULES}/{missing}/graph", headers=headers).status_code == 404
    with session_scope() as session, pytest.raises(NotFoundError):
        graphs.fire_webhook(session, "", {})


def test_catch_up_never_runs_in_tests():
    assert graphs.catch_up() is False


@pytestmark_db
def test_a_canvas_workflow_starts_paused_unless_asked(client, monkeypatch):
    headers = _auth(monkeypatch)
    response = client.post(RULES, json={"name": "Starter", "graph": _graph()}, headers=headers)
    assert response.status_code == 201 and response.get_json()["enabled"] is False
