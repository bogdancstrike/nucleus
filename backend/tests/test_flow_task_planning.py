"""End to end: planning work — two linked tasks, a slip pushed downstream, the task kept as a template and reused."""

from __future__ import annotations

from datetime import timedelta

import pytest

from src.core.utils import clock
from tests.personas import PREFIX, sign_in

pytestmark = pytest.mark.database


def test_a_slip_moves_the_dependant_and_the_task_lives_on_as_a_template(client, monkeypatch):
    headers = sign_in(monkeypatch, "admin")
    today = clock.now().date()

    def task(title, start, due):
        made = client.post(f"{PREFIX}/api/records/task", headers=headers, json={
            "title": title, "start_date": start.isoformat(), "due_date": due.isoformat()})
        assert made.status_code == 201, made.get_json()
        return made.get_json()["id"]

    design = task("Flow design", today, today + timedelta(days=2))
    build = task("Flow build", today + timedelta(days=3), today + timedelta(days=5))
    linked = client.post(f"{PREFIX}/api/work/dependencies", headers=headers,
                         json={"predecessor_id": design, "successor_id": build})
    assert linked.status_code in (200, 201), linked.get_json()

    slipped = client.post(f"{PREFIX}/api/tasks/{design}/schedule", headers=headers,
                          json={"due_date": (today + timedelta(days=6)).isoformat(), "shift_dependants": True})
    assert slipped.status_code == 200, slipped.get_json()
    body = slipped.get_json()
    assert body["violations"] == [] and [item["id"] for item in body["shifted"]] == [build]

    plan = client.get(f"{PREFIX}/api/tasks/{build}/planning", headers=headers)
    assert plan.status_code == 200

    kept = client.post(f"{PREFIX}/api/tasks/{design}/save-as-template", headers=headers,
                       json={"name": "Flow design template"})
    assert kept.status_code == 201, kept.get_json()
    template = kept.get_json()
    assert template["due_in_days"] == 6

    start = today + timedelta(days=10)
    used = client.post(f"{PREFIX}/api/work/templates/{template['id']}/use", headers=headers,
                       json={"start_date": start.isoformat(), "title": "Flow design, again"})
    assert used.status_code == 201, used.get_json()
    copy = client.get(f"{PREFIX}/api/records/task/{used.get_json()['id']}", headers=headers).get_json()
    due = next(field["value"] for field in copy["fields"] if field["name"] == "due_date")
    assert due.startswith((start + timedelta(days=6)).isoformat())

    assert client.delete(f"{PREFIX}/api/work/templates/{template['id']}", headers=headers).status_code == 200
