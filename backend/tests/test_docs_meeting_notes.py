"""The wiki and meeting notes (§48–49): docs meeting notes."""

from __future__ import annotations

from datetime import timedelta
from uuid import UUID, uuid4

import pytest

from tests.docs_support import (  # noqa: F401
    DOCS,
    _user_id,
    people,
    space,
)


@pytest.mark.database
def test_meeting_notes_are_taken_once_per_event_and_actions_become_tasks(client, people):
    from src.core.utils.clock import now
    from src.core.data.db import session_scope
    from src.models.business import CalendarEvent, Task

    with session_scope() as session:
        event = CalendarEvent(
            title="Vendor review", description="- Pricing\n- Renewal terms",
            starts_at=now() - timedelta(hours=2), ends_at=now() - timedelta(hours=1), location="Room 4",
            organizer_id=_user_id("admin"),
            participants=[{"user_id": str(_user_id("manager")), "name": "Mara Manager", "response": "ACCEPTED"}],
        )
        session.add(event)
        session.flush()
        event_id = str(event.id)

    opened = client.post(f"{DOCS}/meetings", json={"event_id": event_id}, headers=people["admin"])
    assert opened.status_code == 200, opened.get_json()
    notes = opened.get_json()
    assert notes["created"] is True
    assert notes["space"]["kind"] == "MEETINGS"
    assert notes["event"]["title"] == "Vendor review"
    assert notes["title"].startswith("Vendor review — ")
    lists = [block for block in notes["blocks"] if block["kind"] == "list"]
    assert lists[0]["items"] == ["Mara Manager"]
    assert lists[1]["items"] == ["Pricing", "Renewal terms"]

    again = client.post(f"{DOCS}/meetings", json={"event_id": event_id}, headers=people["manager"]).get_json()
    assert again["id"] == notes["id"] and again["created"] is False
    assert client.post(f"{DOCS}/meetings", json={"event_id": str(uuid4())},
                       headers=people["admin"]).status_code == 404

    url = f"{DOCS}/pages/{notes['id']}"
    action = next(block for block in notes["blocks"] if block["kind"] == "action")
    assert client.post(f"{url}/actions", json={"block_id": action["id"]},
                       headers=people["admin"]).status_code == 400, "an empty action is not a task"
    action.update(text="Send the renewal draft", assignee_id=str(_user_id("manager")), due_date="2026-12-24")
    client.put(url, json={"blocks": notes["blocks"]}, headers=people["admin"])

    made = client.post(f"{url}/actions", json={"block_id": action["id"]}, headers=people["admin"])
    assert made.status_code == 200, made.get_json()
    page = made.get_json()
    task_id = next(block for block in page["blocks"] if block["id"] == action["id"])["task_id"]
    assert page["tasks"][task_id]["title"] == "Send the renewal draft"
    assert page["tasks"][task_id]["assignee"] == "Mara Manager"
    assert page["tasks"][task_id]["status"] == "NEW"
    assert {link["source"] for link in page["links"]} == {"ACTION"}
    assert client.post(f"{url}/actions", json={"block_id": action["id"]},
                       headers=people["admin"]).status_code == 409
    assert client.post(f"{url}/actions", json={"block_id": "nope"}, headers=people["admin"]).status_code == 404

    listed = client.get(f"{DOCS}/meetings?event_id={event_id}", headers=people["user"]).get_json()
    assert listed["items"][0]["actions"] == 1 and listed["items"][0]["tasks"] == 1
    assert listed["can_edit"] is False

    with session_scope() as session:
        task = session.get(Task, UUID(task_id))
        assert task.assignee_id == _user_id("manager")
        assert task.due_date.date().isoformat() == "2026-12-24"
