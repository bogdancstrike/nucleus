"""Work planning (§18): the timeline, sprints, backlog, templates, recurrence: task page watchers."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from tests.work_planning_support import (  # noqa: F401
    PREFIX,
    _as,
    _day,
    _task,
    pytestmark,
)


def test_planning_detail_watchers_epics_and_lanes(client, monkeypatch):
    headers = _as(monkeypatch)
    epic = _task(client, headers, "An epic", kind="EPIC")
    child = _task(client, headers, "Child of the epic", epic_id=epic["id"], story_points=2)
    sub = _task(client, headers, "A subtask", parent_id=child["id"])
    blocker = _task(client, headers, "The blocker")
    client.post(f"{PREFIX}/api/work/dependencies", headers=headers,
                json={"predecessor_id": blocker["id"], "successor_id": child["id"]})

    watched = client.post(f"{PREFIX}/api/tasks/{child['id']}/watchers", headers=headers, json={})
    assert watched.status_code == 200 and watched.get_json()["watchers"] == 1
    plan = client.get(f"{PREFIX}/api/tasks/{child['id']}/planning", headers=headers).get_json()
    assert plan["epic"]["id"] == epic["id"]
    assert [item["id"] for item in plan["subtasks"]] == [sub["id"]]
    assert [item["id"] for item in plan["blocked_by"]] == [blocker["id"]]
    assert plan["watching"] is True
    epic_plan = client.get(f"{PREFIX}/api/tasks/{epic['id']}/planning", headers=headers).get_json()
    assert [item["id"] for item in epic_plan["children"]] == [child["id"]]
    sub_plan = client.get(f"{PREFIX}/api/tasks/{sub['id']}/planning", headers=headers).get_json()
    assert sub_plan["parent"]["id"] == child["id"]
    unwatched = client.delete(f"{PREFIX}/api/tasks/{child['id']}/watchers", headers=headers, json={})
    assert unwatched.get_json()["watching"] is False
    assert client.post(f"{PREFIX}/api/tasks/{child['id']}/watchers", headers=headers,
                       json={"user_id": "00000000-0000-0000-0000-000000000000"}).status_code == 404

    epics = client.get(f"{PREFIX}/api/work/epics", headers=headers).get_json()["items"]
    mine = next(item for item in epics if item["id"] == epic["id"])
    assert mine["children"] == 1 and mine["points"] == 2

    lanes = client.get(f"{PREFIX}/api/work/lanes", headers=headers).get_json()
    before = {item["status"]: item["wip_limit"] for item in lanes["items"]}
    try:
        changed = client.put(f"{PREFIX}/api/work/lanes", headers=headers, json={"limits": {"CANCELLED": 1}})
        assert changed.status_code == 200
        lane = next(item for item in changed.get_json()["items"] if item["status"] == "CANCELLED")
        assert lane["wip_limit"] == 1 and lane["over_limit"] is (lane["count"] > 1)
        assert client.put(f"{PREFIX}/api/work/lanes", headers=headers, json={"LATER": 2}).status_code == 400
        assert client.put(f"{PREFIX}/api/work/lanes", headers=headers, json={"NEW": 0}).status_code == 400
        assert client.put(f"{PREFIX}/api/work/lanes", headers=headers, json={"NEW": "x"}).status_code == 400
        assert client.put(f"{PREFIX}/api/work/lanes", headers=headers, json={}).status_code == 400
    finally:
        client.put(f"{PREFIX}/api/work/lanes", headers=headers, json={"CANCELLED": before.get("CANCELLED")})


def test_a_status_change_restarts_the_cards_age(client, monkeypatch):
    from src.core.data.db import session_scope
    from src.models.business import Task

    headers = _as(monkeypatch)
    task = _task(client, headers, "Ageing")
    client.put(f"{PREFIX}/api/records/task/{task['id']}", headers=headers, json={"status": "IN_PROGRESS"})
    with session_scope() as session:
        row = session.get(Task, task["id"])
        assert row.status_changed_at is not None
        assert row.status_changed_at > datetime.now(timezone.utc) - timedelta(minutes=5)


def test_templates_make_tasks_and_tasks_make_templates(client, monkeypatch):
    headers = _as(monkeypatch)
    base = f"{PREFIX}/api/work/templates"
    made = client.post(base, headers=headers, json={
        "name": "Test template", "title": "From a template", "kind": "bug", "priority": "high",
        "estimate_hours": 3, "story_points": 2, "due_in_days": 4, "labels": ["urgent"],
        "checklist": [{"text": "First"}, "Second", ""], "cover_color": "#dc2626",
    })
    assert made.status_code == 201, made.get_data(as_text=True)
    template = made.get_json()
    assert [item["text"] for item in template["checklist"]] == ["First", "Second"]

    used = client.post(f"{base}/{template['id']}/use", headers=headers, json={"start_date": _day(0)})
    assert used.status_code == 201, used.get_data(as_text=True)
    task = used.get_json()
    assert task["title"] == "From a template"
    fields = {item["name"]: item["value"] for item in task["fields"]}
    assert fields["kind"] == "BUG" and fields["due_date"].startswith(_day(4))
    assert client.get(f"{base}/{template['id']}", headers=headers).get_json()["usage_count"] == 1

    changed = client.put(f"{base}/{template['id']}", headers=headers, json={"due_in_days": None, "story_points": ""})
    assert changed.status_code == 200 and changed.get_json()["due_in_days"] is None
    for bad in ({"kind": "NOPE"}, {"priority": "NOPE"}, {"estimate_hours": "x"}, {"story_points": 5000},
                {"labels": "a"}, {"due_in_days": -1}, {"due_in_days": "x"}, {"checklist": "x"}, {"name": ""}):
        assert client.put(f"{base}/{template['id']}", headers=headers, json=bad).status_code == 400, bad
    assert client.post(base, headers=headers, json={"name": ""}).status_code == 400

    saved = client.post(f"{PREFIX}/api/tasks/{task['id']}/save-as-template", headers=headers, json={"name": "Copied back"})
    assert saved.status_code == 201 and saved.get_json()["name"] == "Copied back"
    listing = client.get(base, headers=headers, query_string={"q": "Copied"}).get_json()
    assert [item["name"] for item in listing["items"]] == ["Copied back"]
    assert client.delete(f"{base}/{template['id']}", headers=headers).status_code == 200
    assert client.get(f"{base}/{template['id']}", headers=headers).status_code == 404
