"""Workflows as node graphs (§49): the canvas's definition, validation and engine: automation graph shape actions."""

from __future__ import annotations

import pytest

from src.core.data.db import session_scope
from src.core.http.errors import ValidationError
from src.services.automation import graph as graphs
from tests.automation_graph_support import _graph, _tree, pytestmark_db  # noqa: F401


@pytestmark_db
def test_every_problem_is_named_on_its_node():
    graph = graphs.normalize({
        "nodes": [
            {"id": "t", "type": "trigger", "data": {"event": "SCHEDULE", "resource_type": "task",
                                                    "schedule": "nope"}},
            {"id": "t2", "type": "trigger", "data": {}},
            {"id": "c", "type": "condition", "data": {"tree": {}}},
            {"id": "b", "type": "branch", "data": {"tree": _tree("no_such_field")}},
            {"id": "a", "type": "action", "data": {"kind": "TELEPORT"}},
            {"id": "w", "type": "action", "data": {"kind": "WAIT", "minutes": 0}},
            {"id": "lonely", "type": "action", "data": {"kind": "TASK"}},
        ],
        "edges": [
            {"source": "t", "port": "out", "target": "c"},
            {"source": "t", "port": "out", "target": "b"},
            {"source": "c", "port": "nope", "target": "a"},
            {"source": "a", "port": "out", "target": "w"},
            {"source": "w", "port": "out", "target": "a"},
            {"source": "w", "port": "out", "target": "t2"},
        ],
    })
    with session_scope() as session:
        found = graphs.problems(session, graph)
    by_node: dict[str, list[str]] = {}
    for item in found:
        by_node.setdefault(item["node_id"], []).append(item["message"])
    assert any("exactly one trigger" in m for m in by_node["t2"])
    assert any("schedule" in m.lower() for m in by_node["t"])
    assert any("one condition" in m for m in by_node["t"])
    assert any("at least one rule" in m for m in by_node["c"])
    assert any("no 'nope' output" in m for m in by_node["c"])
    assert any("no_such_field" in m for m in by_node["b"])
    assert any("Connect the Yes or No" in m for m in by_node["b"])
    assert any("TELEPORT" in m for m in by_node["a"])
    assert any("one minute to thirty days" in m for m in by_node["w"])
    assert any("back into the trigger" in m for m in by_node["w"])
    assert any("loop" in m for item in found for m in [item["message"]])
    assert any("Not connected" in m for m in by_node["lonely"])


@pytestmark_db
def test_a_graph_needs_a_trigger_a_dataset_and_an_action():
    with session_scope() as session:
        assert graphs.problems(session, {"nodes": [], "edges": []})[0]["message"].startswith("A workflow starts")
        bare = graphs.normalize({"nodes": [{"id": "t", "type": "trigger", "data": {"event": "X"}}]})
        messages = [item["message"] for item in graphs.problems(session, bare)]
        assert any("Choose what starts" in m for m in messages)
        assert any("Choose the dataset" in m for m in messages)
        assert any("at least one action" in m for m in messages)
        unwired = graphs.normalize({"nodes": [
            {"id": "t", "type": "trigger", "data": {"event": "FIELD_CHANGED", "resource_type": "task"}},
            {"id": "f", "type": "trigger", "data": {"event": "FORM_SUBMITTED", "resource_type": "task",
                                                    "form": "no-such-form"}}]})
        messages = [item["message"] for item in graphs.problems(session, unwired)]
        assert any("Connect the trigger" in m for m in messages)
        assert any("which field" in m for m in messages)
        form = graphs.normalize({"nodes": [
            {"id": "t", "type": "trigger", "data": {"event": "FORM_SUBMITTED", "resource_type": "task",
                                                    "form": "no-such-form"}}]})
        assert any("form does not exist" in item["message"] for item in graphs.problems(session, form))
        unfinished = graphs.normalize(_graph(branch=True))
        unfinished["nodes"][1]["data"]["tree"] = {"type": "group", "children1": [
            {"type": "rule", "properties": {"field": "priority", "operator": "select_any_in", "value": []}}]}
        assert any("Finish the rules" in item["message"] for item in graphs.problems(session, unfinished))
        assert graphs.problems(session, graphs.normalize(_graph(branch=True))) == []


@pytestmark_db
@pytest.mark.parametrize("data, message", [
    ({"kind": "UPDATE_FIELD", "field": "nope", "value": 1}, "Choose a field"),
    ({"kind": "UPDATE_FIELD", "field": "priority"}, "Say what to set"),
    ({"kind": "UPDATE_FIELD", "field": "priority", "value": "PURPLE"}, "PURPLE"),
    ({"kind": "ASSIGN"}, "Choose who"),
    ({"kind": "CREATE_RECORD", "resource_type": "nothing"}, "Choose a dataset"),
    ({"kind": "CREATE_RECORD", "resource_type": "task", "values": {}}, "required"),
    ({"kind": "WAIT", "minutes": "soon"}, "how many minutes"),
    ({"kind": "EMAIL", "recipients": {"owner": True}, "template": "no-such-template"}, "No email template"),
    ({"kind": "NOTIFY"}, "who it reaches"),
])
def test_an_action_says_what_it_is_missing(data, message):
    from src.services.records.explorer import resources

    with session_scope() as session, pytest.raises(ValidationError) as error:
        graphs.clean_action(session, data, resources()["task"])
    assert message in error.value.message


@pytestmark_db
def test_actions_that_are_complete_are_cleaned():
    from src.services.records.explorer import resources

    task = resources()["task"]
    with session_scope() as session:
        assert graphs.clean_action(session, {"kind": "UPDATE_FIELD", "field": "title", "value": "{record}!"},
                                   task)["value"] == "{record}!"
        assert graphs.clean_action(session, {"kind": "ASSIGN", "to_owner": True}, task)["to_owner"] is True
        created = graphs.clean_action(session, {"kind": "CREATE_RECORD", "resource_type": "task",
                                                "values": {"title": "Follow up {record}"}}, None)
        assert created["resource_type"] == "task"
        approval = graphs.clean_action(session, {"kind": "APPROVAL", "title": "OK?", "body": "b",
                                                 "assignee_id": "11111111-1111-1111-1111-111111111111"}, task)
        assert approval["title"] == "OK?" and approval["assignee_id"]
        with pytest.raises(ValidationError):
            graphs.clean_action(session, {"kind": "UPDATE_FIELD", "field": "title", "value": "x"}, None)
        assert graphs.assignable_field(resources()["task"]) == "assignee_id"
