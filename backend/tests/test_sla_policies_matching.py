"""SLA policies: business hours, first match wins, pauses, escalations: sla policies matching."""

from __future__ import annotations

from datetime import timedelta

import pytest

from src.models.decisions.sla import BusinessCalendar
from src.services.decisions import sla
from tests.sla_policies_support import (  # noqa: F401
    OFFICE,
    PREFIX,
    SLA,
    _at,
    _open_ticket,
    as_,
    restore_clocks,
)


def test_business_minutes_skip_the_night_the_weekend_and_holidays():
    friday_late = _at("2026-11-13T15:00:00+00:00")  # 16:00 in Berlin
    # Two working hours from Friday 16:00 is Monday 10:00 Berlin = 09:00 UTC.
    assert sla.add_business_minutes(OFFICE, friday_late, 120) == _at("2026-11-16T09:00:00+00:00")
    # Before opening, the clock starts at nine.
    assert sla.add_business_minutes(OFFICE, _at("2026-11-16T05:00:00+00:00"), 30) == _at("2026-11-16T08:30:00+00:00")
    # Christmas Day is skipped.
    christmas_eve = _at("2026-12-24T15:00:00+00:00")
    assert sla.add_business_minutes(OFFICE, christmas_eve, 120).date().isoformat() == "2026-12-28"
    assert sla.business_minutes_between(OFFICE, friday_late, _at("2026-11-16T09:00:00+00:00")) == 120
    assert sla.business_minutes_between(OFFICE, _at("2026-11-16T09:00:00+00:00"), friday_late) == -120
    assert sla.business_minutes_between(None, friday_late, friday_late + timedelta(minutes=90)) == 90
    assert sla.add_business_minutes(None, friday_late, 10) == friday_late + timedelta(minutes=10)
    assert sla.is_open_now(OFFICE, _at("2026-11-16T10:00:00+00:00"))
    assert not sla.is_open_now(OFFICE, _at("2026-11-15T10:00:00+00:00"))
    assert sla.is_open_now(None, friday_late)


def test_a_calendar_with_no_hours_never_loops_forever():
    closed = BusinessCalendar(name="Closed", timezone="Nowhere/Atlantis", hours={}, holidays=[])
    start = _at("2026-11-16T10:00:00+00:00")
    assert sla.add_business_minutes(closed, start, 60) == start + timedelta(minutes=60)


def test_matching_reads_customer_segment_category_and_channel():
    from types import SimpleNamespace

    from src.models.decisions.sla import SlaPolicy

    ticket = SimpleNamespace(customer_id="c1", category="BUG", channel="EMAIL")
    customer = SimpleNamespace(segment="ENTERPRISE")
    assert sla.matches(SlaPolicy(conditions={}), ticket, customer)
    assert sla.matches(SlaPolicy(conditions={"segments": ["ENTERPRISE"], "categories": ["BUG"]}), ticket, customer)
    assert not sla.matches(SlaPolicy(conditions={"segments": ["SMB"]}), ticket, customer)
    assert not sla.matches(SlaPolicy(conditions={"segments": ["SMB"]}), ticket, None)
    assert not sla.matches(SlaPolicy(conditions={"channels": ["PHONE"]}), ticket, customer)
    assert not sla.matches(SlaPolicy(conditions={"categories": ["BILLING"]}), ticket, customer)
    assert not sla.matches(SlaPolicy(conditions={"customer_ids": ["c2"]}), ticket, customer)


@pytest.mark.database
def test_a_policy_change_moves_a_tickets_deadline(client, as_, restore_clocks):
    ticket_id, priority, customer_id = _open_ticket()
    catalogue = client.get(f"{SLA}/catalogue", headers=as_("operator")).json
    assert "Europe/Berlin" in catalogue["timezones"] and catalogue["can_manage"] is False
    assert client.post(f"{SLA}/policies", json={"name": "Test x"}, headers=as_("operator")).status_code == 403

    calendar = client.post(f"{SLA}/calendars", json={
        "name": "Test office", "timezone": "Europe/Berlin",
        "hours": {day: [["09:00", "17:00"]] for day in ("mon", "tue", "wed", "thu", "fri")},
        "holidays": [{"date": "2026-12-25", "name": "Christmas"}]}, headers=as_("admin"))
    assert calendar.status_code == 201, calendar.json
    assert calendar.json["weekly_minutes"] == 5 * 8 * 60

    made = client.post(f"{SLA}/policies", json={
        "name": "Test bugs first", "conditions": {"categories": ["BUG"], "customer_ids": [customer_id]},
        "targets": {priority: {"first_response": 60, "resolution": 600}},
        "calendar_id": calendar.json["id"], "pause_statuses": ["WAITING_CUSTOMER"],
        "escalations": [{"at_percent": 80, "action": "NOTIFY", "target": "assignee"},
                        {"at_percent": 100, "action": "RAISE_PRIORITY"}]}, headers=as_("admin"))
    assert made.status_code == 201, made.json
    policy_id = made.json["id"]
    # Put it first so it wins.
    listed = client.get(f"{SLA}/policies", headers=as_("operator")).json
    ids = [item["id"] for item in listed["items"]]
    ordered = client.put(f"{SLA}/policies/order", json={"ids": [policy_id] + [i for i in ids if i != policy_id]},
                         headers=as_("admin"))
    assert ordered.status_code == 200
    assert ordered.json["items"][0]["id"] == policy_id

    clock = client.get(f"{SLA}/tickets/{ticket_id}", headers=as_("operator")).json
    assert clock["policy"]["name"] == "Test bugs first"
    assert clock["calendar"]["timezone"] == "Europe/Berlin"
    assert clock["targets"] == {"first_response": 60, "resolution": 600}
    first_due = clock["resolution"]["due_at"]
    assert [step["at_percent"] for step in clock["escalations"]] == [80, 100]

    # Tightening the target brings the deadline forward, on the ticket itself.
    client.put(f"{SLA}/policies/{policy_id}", json={"targets": {priority: {"first_response": 30, "resolution": 120}}},
               headers=as_("admin"))
    tighter = client.get(f"{SLA}/tickets/{ticket_id}", headers=as_("operator")).json
    assert tighter["resolution"]["due_at"] < first_due
    record = client.get(f"{PREFIX}/api/records/ticket/{ticket_id}", headers=as_("operator")).json
    due = next(field["value"] for field in record["fields"] if field["name"] == "due_at")
    assert due[:16] == tighter["resolution"]["due_at"][:16]

    assert client.get(f"{SLA}/policies/{policy_id}", headers=as_("operator")).json["name"] == "Test bugs first"
    # A calendar in use cannot be removed; the policy can.
    assert client.delete(f"{SLA}/calendars/{calendar.json['id']}", headers=as_("admin")).status_code == 400
    assert client.delete(f"{SLA}/policies/{policy_id}", headers=as_("admin")).json["removed"] is True
    assert client.delete(f"{SLA}/calendars/{calendar.json['id']}", headers=as_("admin")).json["removed"] is True
    after = client.get(f"{SLA}/tickets/{ticket_id}", headers=as_("operator")).json
    assert after["policy"] is None or after["policy"]["id"] != policy_id
    # With the test's policy gone, a full recompute and sweep is the demo's own.
    applied = client.post(f"{SLA}/apply", headers=as_("admin"))
    assert applied.status_code == 200 and applied.json["tickets"] > 0
    assert client.post(f"{SLA}/apply", headers=as_("operator")).status_code == 403
