"""Creating, editing and deleting a record (§9, §73): record writes lanes."""

from __future__ import annotations

import pytest

from tests.record_writes_support import PREFIX, TASKS, _authenticate, scratch_task  # noqa: F401


@pytest.mark.database
def test_a_lane_change_is_audited_as_a_status_change_with_both_sides(client, monkeypatch, scratch_task):
    headers = _authenticate(monkeypatch)
    client.put(f"{TASKS}/{scratch_task['id']}", json={"status": "IN_PROGRESS"}, headers=headers)

    timeline = client.get(
        f"{PREFIX}/api/audit/timeline?resource_type=task&resource_id={scratch_task['id']}",
        headers=headers,
    ).get_json()

    moved = next(entry for entry in timeline["items"] if entry["action"] == "STATUS_CHANGE")
    change = next(item for item in moved["changes"] if item["field"] == "status")
    assert (change["from"], change["to"]) == ("NEW", "IN_PROGRESS")
    assert "IN_PROGRESS" in moved["message"]
    # And the creation is on the same timeline, so a record's history starts
    # where the record does.
    assert any(entry["action"] == "CREATE" for entry in timeline["items"])
