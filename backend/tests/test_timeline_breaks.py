"""Work planning (§18): the timeline, sprints, backlog, templates, recurrence: timeline breaks."""

from __future__ import annotations

from tests.work_planning_support import (  # noqa: F401
    PREFIX,
    _as,
    _day,
    _project,
    _task,
    pytestmark,
)


def test_a_bar_moves_and_says_which_dependency_it_breaks(client, monkeypatch):
    headers = _as(monkeypatch)
    project = _project(client, headers)
    a = _task(client, headers, "Plan A", project_id=project, start_date=_day(1), due_date=_day(3))
    b = _task(client, headers, "Plan B", project_id=project, start_date=_day(5), due_date=_day(8))
    c = _task(client, headers, "Plan C", project_id=project, start_date=_day(10), due_date=_day(11))

    linked = client.post(f"{PREFIX}/api/work/dependencies", headers=headers,
                         json={"predecessor_id": a["id"], "successor_id": b["id"]})
    assert linked.status_code == 201, linked.get_data(as_text=True)
    assert linked.get_json()["violated"] is False
    assert client.post(f"{PREFIX}/api/work/dependencies", headers=headers,
                       json={"predecessor_id": b["id"], "successor_id": c["id"], "lag_days": 1}).status_code == 201

    # Drag A so it ends after B starts: saved, and the broken link is named.
    moved = client.post(f"{PREFIX}/api/tasks/{a['id']}/schedule", headers=headers,
                        json={"start_date": _day(4), "due_date": _day(6)})
    assert moved.status_code == 200, moved.get_data(as_text=True)
    body = moved.get_json()
    assert body["due_date"] == _day(6)
    assert [item["successor"]["id"] for item in body["violations"]] == [b["id"]]
    assert body["shifted"] == []

    # Shift the dependants: B starts the day after A, C a day after B plus lag.
    shifted = client.post(f"{PREFIX}/api/tasks/{a['id']}/schedule", headers=headers,
                          json={"start_date": _day(4), "due_date": _day(6), "shift_dependants": True})
    assert shifted.status_code == 200
    result = shifted.get_json()
    assert result["violations"] == []
    moves = {item["id"]: item for item in result["shifted"]}
    assert moves[b["id"]]["start_date"] == _day(7) and moves[b["id"]]["due_date"] == _day(10)
    assert moves[c["id"]]["start_date"] == _day(12)

    view = client.get(f"{PREFIX}/api/work/timeline", headers=headers,
                      query_string={"project_id": project, "group": "project"})
    assert view.status_code == 200
    data = view.get_json()
    bars = {item["id"]: item for group in data["groups"] for item in group["items"]}
    assert bars[b["id"]]["start"] == _day(7)
    assert {a["id"], b["id"], c["id"]} <= set(data["critical_path"])
    ours = [link for link in data["dependencies"] if link["predecessor_id"] in (a["id"], b["id"])]
    assert len(ours) == 2 and not any(link["violated"] for link in ours)

    for group in ("epic", "assignee"):
        assert client.get(f"{PREFIX}/api/work/timeline", headers=headers,
                          query_string={"group": group, "from": _day(-5), "to": _day(30), "q": "Plan"}).status_code == 200


def test_dependencies_refuse_loops_duplicates_and_nonsense(client, monkeypatch):
    headers = _as(monkeypatch)
    a = _task(client, headers, "Loop A")
    b = _task(client, headers, "Loop B")
    url = f"{PREFIX}/api/work/dependencies"
    first = client.post(url, headers=headers, json={"predecessor_id": a["id"], "successor_id": b["id"]})
    assert first.status_code == 201
    assert client.post(url, headers=headers, json={"predecessor_id": a["id"], "successor_id": b["id"]}).status_code == 409
    assert client.post(url, headers=headers, json={"predecessor_id": b["id"], "successor_id": a["id"]}).status_code == 400
    assert client.post(url, headers=headers, json={"predecessor_id": a["id"], "successor_id": a["id"]}).status_code == 400
    assert client.post(url, headers=headers, json={"predecessor_id": a["id"], "successor_id": b["id"], "lag_days": "x"}).status_code == 400
    removed = client.delete(f"{url}/{first.get_json()['id']}", headers=headers)
    assert removed.status_code == 200 and removed.get_json()["deleted"] is True
    assert client.delete(f"{url}/{first.get_json()['id']}", headers=headers).status_code == 404


def test_the_timeline_validates_its_window_and_dates(client, monkeypatch):
    headers = _as(monkeypatch)
    assert client.get(f"{PREFIX}/api/work/timeline", headers=headers, query_string={"group": "colour"}).status_code == 400
    assert client.get(f"{PREFIX}/api/work/timeline", headers=headers,
                      query_string={"from": _day(5), "to": _day(1)}).status_code == 400
    assert client.get(f"{PREFIX}/api/work/timeline", headers=headers, query_string={"from": "soon"}).status_code == 400
    task = _task(client, headers, "Backwards")
    back = client.post(f"{PREFIX}/api/tasks/{task['id']}/schedule", headers=headers,
                       json={"start_date": _day(5), "due_date": _day(1)})
    assert back.status_code == 400


def test_a_viewer_reads_the_plan_and_cannot_change_it(client, monkeypatch):
    admin = _as(monkeypatch)
    task = _task(client, admin, "Viewer reads")
    viewer = _as(monkeypatch, "viewer", "viewer")
    view = client.get(f"{PREFIX}/api/work/timeline", headers=viewer)
    assert view.status_code == 200 and view.get_json()["can_edit"] is False
    assert client.post(f"{PREFIX}/api/tasks/{task['id']}/schedule", headers=viewer,
                       json={"start_date": _day(1)}).status_code == 403
    assert client.post(f"{PREFIX}/api/work/sprints", headers=viewer, json={"name": "No"}).status_code == 403
    assert client.put(f"{PREFIX}/api/work/lanes", headers=viewer, json={"IN_PROGRESS": 3}).status_code == 403
