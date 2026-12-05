"""Time tracking: one timer, honest totals, weeks that lock when submitted: time tracking reports."""

from __future__ import annotations

import csv
import io
from datetime import date, timedelta

import pytest

from tests.time_tracking_support import (  # noqa: F401
    TIME,
    WEEK,
    _ids,
    _no_running_timer,
    as_,
)

pytestmark = pytest.mark.database


def test_reports_group_five_ways_and_only_approvers_see_everyone(client, as_):
    task, ticket, _ = _ids()
    headers = as_("operator")
    client.post(f"{TIME}/entries", json={"subject_type": "task", "subject_id": task,
                                         "work_date": WEEK.isoformat(), "minutes": 50}, headers=headers)
    client.post(f"{TIME}/entries", json={"subject_type": "ticket", "subject_id": ticket,
                                         "work_date": WEEK.isoformat(), "minutes": 70, "billable": False},
                headers=headers)
    span = {"from": WEEK.isoformat(), "to": (WEEK + timedelta(days=6)).isoformat()}
    for group in ("person", "project", "customer", "subject", "day"):
        result = client.get(f"{TIME}/report", query_string={**span, "group_by": group}, headers=headers)
        assert result.status_code == 200, (group, result.json)
        assert result.json["total_minutes"] >= 120
    mine = client.get(f"{TIME}/report", query_string={**span, "billable": "true"}, headers=headers).json
    assert mine["can_see_everyone"] is False and mine["billable_minutes"] == mine["total_minutes"]
    everyone = client.get(f"{TIME}/report", query_string=span, headers=as_("manager")).json
    assert everyone["can_see_everyone"] is True
    assert client.get(f"{TIME}/report", query_string={"group_by": "mood"}, headers=headers).status_code == 400
    assert client.get(f"{TIME}/report", query_string={"from": "2021-03-10", "to": "2021-03-01"},
                      headers=headers).status_code == 400

    exported = client.get(f"{TIME}/export", query_string={**span, "format": "csv"}, headers=headers)
    assert exported.status_code == 200
    assert "attachment" in exported.headers["Content-Disposition"]
    lines = list(csv.DictReader(io.StringIO(exported.get_data(as_text=True))))
    assert {line["Minutes"] for line in lines} >= {"50", "70"}
    assert {line["Billable"] for line in lines} == {"yes", "no"}
    xlsx = client.get(f"{TIME}/export", query_string={**span, "format": "xlsx"}, headers=headers)
    assert xlsx.status_code == 200 and xlsx.data[:2] == b"PK"
    assert client.get(f"{TIME}/export", query_string={"format": "pdf"}, headers=headers).status_code == 400


def test_the_subject_picker_offers_recent_work_and_searches(client, as_):
    task, _, _ = _ids()
    headers = as_("operator")
    client.post(f"{TIME}/entries", json={"subject_type": "task", "subject_id": task,
                                         "work_date": WEEK.isoformat(), "minutes": 15}, headers=headers)
    recent = client.get(f"{TIME}/subjects", headers=headers).json
    assert any(item["subject_id"] == task and item["recent"] for item in recent["items"])
    found = client.get(f"{TIME}/subjects", query_string={"q": "a"}, headers=headers).json
    assert {item["subject_type"] for item in found["items"]} <= {"task", "ticket", "project"}
    assert found["items"]


def test_week_and_entries_validate_their_arguments(client, as_):
    headers = as_("operator")
    assert client.get(f"{TIME}/week", query_string={"week": "soon"}, headers=headers).status_code == 400
    assert client.get(f"{TIME}/entries", query_string={"user_id": "all"}, headers=headers).status_code == 403
    assert client.get(f"{TIME}/entries", query_string={"user_id": "all", "billable": "true",
                                                       "order": "asc"},
                      headers=as_("manager")).status_code == 200
    assert client.delete(f"{TIME}/entries/11111111-1111-1111-1111-111111111111",
                         headers=headers).status_code == 404


def test_week_start_is_a_monday():
    from src.services.decisions.timekeeping import week_start

    assert week_start(date(2026, 11, 15)) == date(2026, 11, 9)
    assert week_start(date(2026, 11, 9)) == date(2026, 11, 9)
