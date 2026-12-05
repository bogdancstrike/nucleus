"""The AI assistant (§41–46): conversations, streamed turns, Data-mode tools,: assistant data mode tools and filters."""

from __future__ import annotations

import json

import pytest

from tests.assistant_support import (  # noqa: F401
    BASE,
    _auth,
    _fake_model,
    _principal,
    _script,
)


@pytest.mark.database
def test_tools_answer_through_the_callers_permissions():
    from src.core.data.db import session_scope
    from src.services.ai import tools as tools

    admin = _principal()
    with session_scope() as session:
        out, cites, summary = tools.run(session, "count_records",
                                        {"dataset": "ticket", "group_by": "status", "metric": "avg",
                                         "metric_field": "reopen_count"}, principal=admin)
        data = json.loads(out)
        assert data["total"] > 0 and data["by"] == "status" and data["groups"][0]["count"] > 0
        assert data["metric"]["op"] == "avg" and summary.startswith("Counted") and cites == []

        rows = json.loads(tools.run(session, "search_records", {"dataset": "project", "text": "", "sort": "name",
                                                                "order": "asc", "limit": 2}, principal=admin)[0])
        first = rows["rows"][0]["id"]
        out, cites, summary = tools.run(session, "get_record", {"dataset": "project", "id": first}, principal=admin)
        assert json.loads(out)["id"] == first and cites[0]["path"] == f"/projects/{first}" and summary.startswith("Read")

        out, cites, summary = tools.run(session, "global_search", {"text": "a"}, principal=admin)
        assert "Searched everything" in summary

        assert "error" in json.loads(tools.run(session, "nope", {}, principal=admin)[0])
        assert "error" in json.loads(tools.run(session, "get_record", {"__invalid_json__": "x"}, principal=admin)[0])
        refused = json.loads(tools.run(session, "count_records", {"dataset": "unicorns"}, principal=admin)[0])
        assert "error" in refused
        bad = json.loads(tools.run(session, "count_records", {"dataset": "ticket", "group_by": "colour"},
                                   principal=admin)[0])
        assert "error" in bad
        bad = json.loads(tools.run(session, "count_records", {"dataset": "ticket", "metric": "sum",
                                                              "metric_field": "subject"}, principal=admin)[0])
        assert "error" in bad
        bad = json.loads(tools.run(session, "search_records", {"dataset": "ticket", "limit": "many"},
                                   principal=admin)[0])
        assert "error" in bad

        # Without records.view the datasets are not there to read.
        viewer = _principal(permissions=("ai.use",))
        assert tools.definitions(viewer)[0]["function"]["parameters"]["properties"]["dataset"]["enum"] == []
        assert "no datasets" in tools.catalogue_text(viewer)
        assert "error" in json.loads(tools.run(session, "search_records", {"dataset": "ticket"}, principal=viewer)[0])


@pytest.mark.database
def test_a_described_filter_is_repaired_into_the_builder_tree(client, monkeypatch):
    h = _auth(monkeypatch)
    answer = {"explanation": "Open or assigned high-priority tickets of mine due soon.", "tree": {
        "type": "group", "properties": {"conjunction": "AND"}, "children1": [
            {"type": "rule", "properties": {"field": "statsu", "operator": "in", "value": [["open", "Assigned"]]}},
            {"type": "rule", "properties": {"field": "Priority", "operator": "is", "value": ["high"]}},
            {"type": "rule", "properties": {"field": "colour", "operator": "eq", "value": ["red"]}},
            {"type": "rule", "properties": {"field": "category", "operator": "contains", "value": ["billing"]}},
            {"type": "rule", "properties": {"field": "assignee_id", "operator": "eq", "value": ["@me"]}},
            {"type": "rule", "properties": {"field": "sla_breached", "operator": "eq", "value": ["yes"]}},
            {"type": "group", "properties": {"conjunction": "or"}, "children1": [
                {"type": "rule", "properties": {"field": "due_at", "operator": "between", "value": ["today", "+7d"]}},
                {"type": "rule", "properties": {"field": "reopen_count", "operator": "gte", "value": ["2"]}},
                {"type": "rule", "properties": {"field": "subject", "operator": "gt", "value": ["x"]}},
            ]},
        ]}}
    _script(json.dumps(answer))
    response = client.post(f"{BASE}/filters", json={"resource_type": "ticket", "question": "my urgent tickets",
                                                    "current_tree": answer["tree"]}, headers=h)
    assert response.status_code == 200, response.get_data(as_text=True)
    body = response.get_json()
    assert body["source"] == "ai" and body["resource_type"] == "ticket"
    rules = list(body["tree"]["children1"].values())
    by_field = {r["properties"]["field"]: r["properties"] for r in rules if r["type"] == "rule"}
    assert by_field["status"]["operator"] == "select_any_in" and by_field["status"]["value"] == [["OPEN", "ASSIGNED"]]
    assert by_field["priority"]["operator"] == "select_equals" and by_field["priority"]["value"] == ["HIGH"]
    assert by_field["category"]["operator"] == "select_equals" and by_field["category"]["value"] == ["BILLING"]
    assert by_field["assignee_id"]["value"] == [str(_principal().user_id)]
    assert by_field["sla_breached"]["value"] == [True] and by_field["sla_breached"]["valueType"] == ["boolean"]
    group = next(r for r in rules if r["type"] == "group")
    inner = {r["properties"]["field"]: r["properties"] for r in group["children1"].values()}
    assert group["properties"]["conjunction"] == "OR"
    assert inner["due_at"]["operator"] == "between" and len(inner["due_at"]["value"]) == 2
    assert inner["reopen_count"]["value"] == [2] and inner["reopen_count"]["operator"] == "greater_or_equal"
    assert "subject" not in inner  # text has no "greater than"
    assert "colour" not in by_field and any("colour" in n for n in body["notes"])
    assert body["rule_count"] == 7 and isinstance(body["match_count"], int) and "Status" in body["condition_text"]
