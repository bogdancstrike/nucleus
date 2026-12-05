"""Time tracking: one timer, honest totals, weeks that lock when submitted: time tracking week."""

from __future__ import annotations

from datetime import timedelta

import pytest

from tests.time_tracking_support import (  # noqa: F401
    PREFIX,
    TIME,
    WEEK,
    _ids,
    _no_running_timer,
    as_,
)

pytestmark = pytest.mark.database


def test_the_week_grid_adds_up_and_a_cell_cannot_go_below_its_timed_entries(client, as_):
    task, ticket, _ = _ids()
    headers = as_("operator")
    monday, tuesday = WEEK, WEEK + timedelta(days=1)
    client.post(f"{TIME}/entries", json={"subject_type": "task", "subject_id": task,
                                         "work_date": monday.isoformat(), "minutes": 30}, headers=headers)

    grid = client.put(f"{TIME}/cell", json={"subject_type": "task", "subject_id": task,
                                            "date": monday.isoformat(), "minutes": 120}, headers=headers)
    assert grid.status_code == 200, grid.json
    row = next(item for item in grid.json["rows"] if item["subject_id"] == task)
    assert row["cells"][monday.isoformat()] == 120
    assert row["fixed"][monday.isoformat()] == 30

    lowered = client.put(f"{TIME}/cell", json={"subject_type": "task", "subject_id": task,
                                               "date": monday.isoformat(), "minutes": 45}, headers=headers)
    assert next(item for item in lowered.json["rows"] if item["subject_id"] == task)["cells"][monday.isoformat()] == 45
    refused = client.put(f"{TIME}/cell", json={"subject_type": "task", "subject_id": task,
                                               "date": monday.isoformat(), "minutes": 10}, headers=headers)
    assert refused.status_code == 409 and refused.json["details"]["fixed_minutes"] == 30

    client.put(f"{TIME}/cell", json={"subject_type": "ticket", "subject_id": ticket,
                                     "date": tuesday.isoformat(), "minutes": 60}, headers=headers)
    cleared = client.put(f"{TIME}/cell", json={"subject_type": "task", "subject_id": task,
                                               "date": monday.isoformat(), "minutes": 30}, headers=headers)
    week = cleared.json
    assert week["day_totals"][monday.isoformat()] == 30
    assert week["day_totals"][tuesday.isoformat()] == 60
    assert week["total_minutes"] == 90
    assert week["can_submit"] is True and week["timesheet"]["status"] == "DRAFT"
    assert week["previous_week"] == (WEEK - timedelta(days=7)).isoformat()


def test_submit_locks_the_week_reject_unlocks_it_and_approve_closes_it(client, as_):
    task, _, _ = _ids()
    headers = as_("operator")
    assert client.post(f"{TIME}/submit", json={"week": WEEK.isoformat()},
                       headers=headers).status_code == 400  # nothing in it yet
    entry = client.post(f"{TIME}/entries", json={"subject_type": "task", "subject_id": task,
                                                  "work_date": WEEK.isoformat(), "minutes": 240},
                        headers=headers).json

    submitted = client.post(f"{TIME}/submit", json={"week": WEEK.isoformat(), "note": "Busy week"},
                            headers=headers)
    assert submitted.status_code == 200, submitted.json
    assert submitted.json["timesheet"]["status"] == "SUBMITTED"
    assert submitted.json["locked"] is True and submitted.json["can_edit"] is False
    approval_id = submitted.json["timesheet"]["approval_id"]

    # Locked: nothing in the week moves.
    assert client.put(f"{TIME}/entries/{entry['id']}", json={"minutes": 10}, headers=headers).status_code == 409
    assert client.post(f"{TIME}/entries", json={"subject_type": "task", "subject_id": task,
                                                 "work_date": WEEK.isoformat(), "minutes": 5},
                       headers=headers).status_code == 409
    assert client.post(f"{TIME}/submit", json={"week": WEEK.isoformat()}, headers=headers).status_code == 409

    # The manager sees it on the team view and in the approvals inbox.
    team = client.get(f"{TIME}/team", query_string={"week": WEEK.isoformat()}, headers=as_("manager")).json
    assert any(row["status"] == "SUBMITTED" and row["total_minutes"] == 240 for row in team["items"])
    detail = client.get(f"{PREFIX}/api/approvals/{approval_id}", headers=as_("manager")).json
    assert detail["kind"] == "timesheet"
    assert sum(day["minutes"] for day in detail["details"]["days"]) == 240
    peek = client.get(f"{TIME}/week", query_string={"week": WEEK.isoformat(),
                                                    "user_id": submitted.json["user"]["id"]},
                      headers=as_("manager")).json
    assert peek["total_minutes"] == 240 and peek["can_edit"] is False
    assert client.get(f"{TIME}/week", query_string={"user_id": submitted.json["user"]["id"]},
                      headers=as_("analyst")).status_code == 403
    assert client.get(f"{TIME}/team", headers=as_("analyst")).status_code == 403

    rejected = client.post(f"{PREFIX}/api/approvals/{approval_id}/decision",
                           json={"decision": "reject", "comment": "Split the review"}, headers=as_("manager"))
    assert rejected.json["status"] == "REJECTED"
    reopened = client.get(f"{TIME}/week", query_string={"week": WEEK.isoformat()}, headers=headers).json
    assert reopened["timesheet"]["status"] == "REJECTED" and reopened["can_edit"] is True
    assert reopened["timesheet"]["decision_comment"] == "Split the review"

    resubmitted = client.post(f"{TIME}/submit", json={"week": WEEK.isoformat()}, headers=headers).json
    second = resubmitted["timesheet"]["approval_id"]
    assert second != approval_id
    client.post(f"{PREFIX}/api/approvals/{second}/decision", json={"decision": "approve"}, headers=as_("manager"))
    final = client.get(f"{TIME}/week", query_string={"week": WEEK.isoformat()}, headers=headers).json
    assert final["timesheet"]["status"] == "APPROVED" and final["locked"] is True


def test_withdrawing_a_submitted_week_opens_it_again(client, as_):
    task, _, _ = _ids()
    headers = as_("analyst")
    week = WEEK + timedelta(days=14)
    client.post(f"{TIME}/entries", json={"subject_type": "task", "subject_id": task,
                                         "work_date": week.isoformat(), "minutes": 60}, headers=headers)
    submitted = client.post(f"{TIME}/submit", json={"week": week.isoformat()}, headers=headers).json
    client.post(f"{PREFIX}/api/approvals/{submitted['timesheet']['approval_id']}/withdraw", headers=headers)
    after = client.get(f"{TIME}/week", query_string={"week": week.isoformat()}, headers=headers).json
    assert after["timesheet"]["status"] == "DRAFT" and after["can_edit"] is True
