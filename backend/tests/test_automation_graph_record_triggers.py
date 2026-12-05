"""Workflows as node graphs (§49): the canvas's definition, validation and engine: automation graph record triggers."""

from __future__ import annotations

from sqlalchemy import select

from src.core.data.db import session_scope
from src.services.automation import graph as graphs
from tests.automation_graph_support import (  # noqa: F401
    PREFIX,
    RULES,
    TASKS,
    _auth,
    _create,
    _graph,
    _runs,
    _task,
    pytestmark_db,
)


@pytestmark_db
def test_the_catalogue_offers_the_canvas_palette(client, monkeypatch):
    headers = _auth(monkeypatch)
    catalogue = client.get(f"{PREFIX}/api/automations/catalog", headers=headers).get_json()
    assert {a["kind"] for a in catalogue["actions"]} == {"NOTIFY", "EMAIL", "TASK", "WEBHOOK"}
    assert {"UPDATE_FIELD", "ASSIGN", "CREATE_RECORD"} <= {a["kind"] for a in catalogue["canvas_actions"]}
    assert {t["event"] for t in catalogue["triggers"]} == set(graphs.TRIGGERS)
    assert {f["kind"] for f in catalogue["flow"]} == {"WAIT", "APPROVAL"}
    assert catalogue["approvals"] is True and isinstance(catalogue["forms"], list)


@pytestmark_db
def test_a_test_run_reports_the_path_one_record_takes(client, monkeypatch):
    headers = _auth(monkeypatch)
    rule = _create(client, headers, _graph(branch=True), enabled=False)
    high = _task(client, headers, priority="HIGH")
    low = _task(client, headers, priority="LOW")

    samples = client.get(f"{RULES}/{rule['id']}/samples?q=Graph", headers=headers).get_json()["items"]
    assert any(item["id"] == high["id"] for item in samples)

    traced = client.post(f"{RULES}/{rule['id']}/test", json={"record_id": high["id"]}, headers=headers).get_json()
    assert [(n["node_id"], n["state"]) for n in traced["nodes"]] == [("t", "started"), ("b", "yes"), ("yes", "done")]
    assert traced["edges"] == ["e1", "e2"] and traced["actions"][0]["detail"].startswith("would")
    traced = client.post(f"{RULES}/{rule['id']}/test", json={"record_id": low["id"], "graph": "published"},
                         headers=headers).get_json()
    assert [n["node_id"] for n in traced["nodes"]] == ["t", "b", "no"]
    # Writes nothing: no run, no notification, no field set.
    assert _runs(rule["id"]) == []
    assert client.post(f"{RULES}/{rule['id']}/test", json={"record_id": "11111111-1111-1111-1111-111111111111"},
                       headers=headers).status_code == 404


@pytestmark_db
def test_creating_a_record_fires_the_workflow_down_the_right_branch(client, monkeypatch):
    headers = _auth(monkeypatch)
    rule = _create(client, headers, _graph(branch=True))
    _task(client, headers, priority="HIGH")
    low = _task(client, headers, priority="LOW")
    runs = _runs(rule["id"])
    assert len(runs) == 2 and all(fired == 1 and not dry for fired, dry, _ in runs)
    assert runs[0][2]["nodes"]["b"] == {"in": 1, "true": 1}
    assert runs[1][2]["nodes"]["no"] == {"in": 1, "ok": 1}
    assert runs[1][2]["trigger"]["event"] == "RECORD_CREATED"
    # The "no" side set progress — written as the rule's author, through the records API.
    got = client.get(f"{TASKS}/{low['id']}", headers=headers).get_json()
    assert next(f for f in got["fields"] if f["name"] == "progress")["value"] in (5, 5.0, "5")
    # That write did not fire the workflow again (no third run).
    assert len(_runs(rule["id"])) == 2
    stats = client.get(f"{RULES}/{rule['id']}/graph", headers=headers).get_json()["stats"]
    assert stats["runs"] == 2 and stats["nodes"]["t"]["in"] == 2 and stats["edges"]["e1"] == 2


@pytestmark_db
def test_an_edit_and_a_field_change_fire_their_workflows(client, monkeypatch):
    headers = _auth(monkeypatch)
    updated = _create(client, headers, _graph("RECORD_UPDATED"))
    changed = _create(client, headers, _graph("FIELD_CHANGED", extra={"field": "status", "to": "DONE"},
                                              actions=[{"kind": "ASSIGN", "to_owner": True}]))
    paused = _create(client, headers, _graph("RECORD_UPDATED"), enabled=False)
    task = _task(client, headers)
    assert _runs(updated["id"]) == [] and _runs(changed["id"]) == []
    client.put(f"{TASKS}/{task['id']}", json={"status": "IN_PROGRESS"}, headers=headers)
    assert len(_runs(updated["id"])) == 1 and _runs(changed["id"]) == []
    client.put(f"{TASKS}/{task['id']}", json={"status": "DONE"}, headers=headers)
    assert len(_runs(changed["id"])) == 1 and _runs(paused["id"]) == []
    got = client.get(f"{TASKS}/{task['id']}", headers=headers).get_json()
    assert next(f for f in got["fields"] if f["name"] == "assignee_id")["value"]


@pytestmark_db
def test_create_record_and_a_failing_action_are_recorded(client, monkeypatch):
    headers = _auth(monkeypatch)
    rule = _create(client, headers, _graph(actions=[
        {"kind": "CREATE_RECORD", "resource_type": "task", "values": {"title": "Follow up {record}"}},
        {"kind": "UPDATE_FIELD", "field": "assignee_id", "value": "{record}"},
    ]))
    _task(client, headers, title="Seed of follow-up")
    (fired, _dry, detail), = _runs(rule["id"])
    actions = detail["sample"][0]["actions"]
    assert actions[0]["ok"] is True and actions[1]["ok"] is False
    assert detail["nodes"]["a1"]["failed"] == 1


@pytestmark_db
def test_a_form_submission_fires_a_form_trigger_only(monkeypatch):
    from src.core.auth import Principal
    from src.models.identity import User
    from src.services.records import writes as record_writes

    with session_scope() as session:
        owner = session.scalar(select(User).where(User.username == "admin"))
        principal = Principal(user_id=owner.id, subject="", email="", username="admin", full_name="Ada",
                              role_code="ADMINISTRATOR", permissions=frozenset({"automations.manage",
                                                                                  "records.view", "records.create"}))
        from src.models.platform import AlertRule

        rule = AlertRule(name="Form trigger", resource_type="task", enabled=True, owner_id=owner.id,
                         actions=[], cooldown_minutes=0)
        session.add(rule)
        session.flush()
        graphs.create_with_graph(session, rule, _graph("FORM_SUBMITTED", extra={"form": ""}),
                                 principal=principal)
        form_principal = Principal(user_id=owner.id, subject="", email="", username="form:bug-report",
                                   full_name="form", role_code="SYSTEM",
                                   permissions=frozenset({"records.view", "records.create"}))
        record_writes.create(session, "task", {"title": "From a form"}, principal=form_principal)
        record_writes.create(session, "task", {"title": "Typed in"}, principal=principal)
        assert rule.trigger_count == 1
