"""Time tracking: one timer, honest totals, weeks that lock when submitted: time tracking timer."""

from __future__ import annotations

from datetime import timedelta

import pytest

from tests.time_tracking_support import (  # noqa: F401
    TIME,
    WEEK,
    _ids,
    _no_running_timer,
    as_,
)

pytestmark = pytest.mark.database


def test_one_timer_at_a_time_and_stopping_logs_the_minutes(client, as_):
    task, ticket, _ = _ids()
    headers = as_("operator")
    assert client.get(f"{TIME}/timer", headers=headers).json["running"] is None

    started = client.post(f"{TIME}/timer", json={"subject_type": "task", "subject_id": task}, headers=headers)
    assert started.status_code == 200, started.json
    assert started.json["running"]["subject_type"] == "task"
    assert started.json["running"]["link"] == f"/tasks/{task}"

    # Pressing start on the same thing again is the same timer.
    same = client.post(f"{TIME}/timer", json={"subject_type": "task", "subject_id": task}, headers=headers)
    assert same.json["running"]["id"] == started.json["running"]["id"]

    switched = client.post(f"{TIME}/timer", json={"subject_type": "ticket", "subject_id": ticket},
                           headers=headers)
    assert switched.json["stopped"]["id"] == started.json["running"]["id"]
    assert switched.json["stopped"]["minutes"] >= 1
    current = client.get(f"{TIME}/timer", headers=headers).json
    assert current["running"]["subject_type"] == "ticket"
    assert current["running"]["elapsed_seconds"] >= 0

    # A running entry cannot be edited.
    running_id = current["running"]["id"]
    assert client.put(f"{TIME}/entries/{running_id}", json={"minutes": 5}, headers=headers).status_code == 409

    stopped = client.post(f"{TIME}/timer/stop", json={"note": "Call with the customer", "billable": False},
                          headers=headers)
    assert stopped.json["stopped"]["note"] == "Call with the customer"
    assert stopped.json["stopped"]["billable"] is False
    assert client.post(f"{TIME}/timer/stop", json={}, headers=headers).status_code == 404

    on = client.get(f"{TIME}/on", query_string={"subject_type": "ticket", "subject_id": ticket},
                    headers=headers).json
    assert on["my_minutes"] >= 1 and on["entries"]


def test_a_timer_needs_something_real_to_run_against(client, as_):
    headers = as_("operator")
    assert client.post(f"{TIME}/timer", json={"subject_type": "order", "subject_id": "x"},
                       headers=headers).status_code == 400
    assert client.post(f"{TIME}/timer", json={"subject_type": "task",
                                              "subject_id": "11111111-1111-1111-1111-111111111111"},
                       headers=headers).status_code == 400


def test_manual_entries_by_duration_or_by_start_and_end(client, as_):
    task, _, project = _ids()
    headers = as_("operator")
    by_duration = client.post(f"{TIME}/entries", json={
        "subject_type": "task", "subject_id": task, "work_date": WEEK.isoformat(), "minutes": 90,
        "note": "Design review", "billable": True}, headers=headers)
    assert by_duration.status_code == 201, by_duration.json
    assert by_duration.json["minutes"] == 90 and by_duration.json["source"] == "MANUAL"

    by_span = client.post(f"{TIME}/entries", json={
        "subject_type": "project", "subject_id": project,
        "started_at": f"{WEEK.isoformat()}T09:00:00+00:00", "ended_at": f"{WEEK.isoformat()}T10:15:00+00:00"},
        headers=headers)
    assert by_span.json["minutes"] == 75

    for bad in ({"subject_type": "task", "subject_id": task},
                {"subject_type": "task", "subject_id": task, "minutes": 2000},
                {"subject_type": "task", "subject_id": task, "minutes": "lots"},
                {"subject_type": "task", "subject_id": task, "work_date": "yesterday", "minutes": 5},
                {"subject_type": "task", "subject_id": task, "started_at": "2021-03-01T10:00:00+00:00",
                 "ended_at": "2021-03-01T09:00:00+00:00"},
                {"subject_type": "task", "subject_id": task, "started_at": "nope", "ended_at": "later"}):
        assert client.post(f"{TIME}/entries", json=bad, headers=headers).status_code == 400, bad

    edited = client.put(f"{TIME}/entries/{by_duration.json['id']}",
                        json={"minutes": 60, "note": "Shorter", "billable": False,
                              "subject_type": "project", "subject_id": project}, headers=headers)
    assert edited.json["minutes"] == 60 and edited.json["subject_type"] == "project"
    assert client.put(f"{TIME}/entries/{by_duration.json['id']}", json={"minutes": 0},
                      headers=headers).status_code == 400

    # Somebody else's entry does not exist, as far as anybody else is concerned.
    assert client.put(f"{TIME}/entries/{by_duration.json['id']}", json={"minutes": 5},
                      headers=as_("analyst")).status_code == 404

    listed = client.get(f"{TIME}/entries", query_string={"from": WEEK.isoformat(),
                                                          "to": (WEEK + timedelta(days=6)).isoformat(),
                                                          "billable": "false", "subject_type": "project"},
                        headers=headers).json
    assert listed["total"] == 1 and listed["total_minutes"] == 60

    assert client.delete(f"{TIME}/entries/{by_span.json['id']}", headers=headers).json["removed"] is True
