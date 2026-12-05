"""Feature flags, enforced end to end (§27): feature flags database."""

from __future__ import annotations

import uuid

import pytest

from src.core.runtime import features
from src.core.runtime.feature_catalogue import FEATURES_BY_KEY
from tests.feature_flags_support import PREFIX, _all_on, _authenticate, _state, flags, temp_flag  # noqa: F401


@pytest.mark.database
def test_a_flag_change_reaches_the_gate_and_the_profile_at_once(client, monkeypatch, temp_flag):
    """Create off → refused; switch on → served; /api/me says so immediately."""
    headers = _authenticate(monkeypatch)
    monkeypatch.setitem(features._rule_owner, f"{PREFIX}/api/maps/catalog", temp_flag)

    created = client.post(f"{PREFIX}/admin/flags", json={"key": temp_flag, "name": "Temp"}, headers=headers)
    assert created.status_code == 201
    assert created.get_json()["in_catalogue"] is False
    assert client.get(f"{PREFIX}/api/maps/catalog", headers=headers).get_json()["feature"] == temp_flag
    assert client.get(f"{PREFIX}/api/me", headers=headers).get_json()["features"][temp_flag] is False

    switched = client.put(
        f"{PREFIX}/admin/flags/{temp_flag}",
        json={"enabled": True, "rollout_percentage": 100}, headers=headers,
    )
    assert switched.status_code == 200
    assert client.get(f"{PREFIX}/api/maps/catalog", headers=headers).status_code == 200
    assert client.get(f"{PREFIX}/api/me", headers=headers).get_json()["features"][temp_flag] is True

    # Targeting: on for a group and an organization only.
    org = str(uuid.uuid4())
    answer = client.put(
        f"{PREFIX}/admin/flags/{temp_flag}",
        json={"rollout_percentage": 0, "target_group_ids": ["Nobody"], "target_organization_ids": [org]},
        headers=headers,
    ).get_json()
    assert answer["target_group_ids"] == ["Nobody"]
    assert answer["target_organization_ids"] == [org]
    assert client.get(f"{PREFIX}/api/maps/catalog", headers=headers).get_json()["error"] == "feature_disabled"

    history = client.get(f"{PREFIX}/admin/flags/{temp_flag}/history", headers=headers).get_json()
    assert len(history["items"]) == 3
    assert history["items"][0]["after"]["target_organization_ids"] == [org]

    client.put(f"{PREFIX}/admin/flags/{temp_flag}", json={"enabled": False}, headers=headers)
    assert client.delete(f"{PREFIX}/admin/flags/{temp_flag}", headers=headers).status_code == 200


@pytest.mark.database
def test_flag_history_and_preview_validate_their_input(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    assert client.get(f"{PREFIX}/admin/flags/no-such-flag/history", headers=headers).status_code == 404
    assert client.get(f"{PREFIX}/admin/flags/maps/history?limit=nope", headers=headers).status_code == 200
    assert client.get(f"{PREFIX}/admin/flags/preview", headers=headers).status_code == 400
    missing = client.get(f"{PREFIX}/admin/flags/preview?user_id={uuid.uuid4()}", headers=headers)
    assert missing.status_code == 404


@pytest.mark.database
def test_preview_as_a_role_and_as_a_person(client, monkeypatch, flags):
    headers = _authenticate(monkeypatch)
    flags.set(_all_on(
        maps=_state("maps", rollout_percentage=0, target_roles=("ADMINISTRATOR",)),
        chat=_state("chat", rollout_percentage=40),
    ))
    viewer = client.get(f"{PREFIX}/admin/flags/preview?role=viewer", headers=headers).get_json()
    assert viewer["role"] == "VIEWER"
    assert viewer["features"]["maps"] is False
    assert "maps" in viewer["off"]
    assert viewer["depends_on_person"] == ["chat"]
    admin = client.get(f"{PREFIX}/admin/flags/preview?role=ADMINISTRATOR", headers=headers).get_json()
    assert admin["features"]["maps"] is True

    me = client.get(f"{PREFIX}/api/me", headers=headers).get_json()["user"]
    person = client.get(f"{PREFIX}/admin/flags/preview?user_id={me['id']}", headers=headers).get_json()
    assert person["user_id"] == me["id"]
    assert person["depends_on_person"] == []


@pytest.mark.database
def test_the_flag_list_carries_the_catalogue_and_filters(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    body = client.get(f"{PREFIX}/admin/flags", headers=headers).get_json()
    rows = {row["key"]: row for row in body["items"]}
    assert set(FEATURES_BY_KEY) <= set(rows)
    assert rows["time-tracking"]["area"] == "work"
    assert "/time" in rows["time-tracking"]["controls"]["routes"]
    assert any(area["key"] == "ai" for area in body["areas"])

    ai = client.get(f"{PREFIX}/admin/flags?area=ai", headers=headers).get_json()
    assert ai["items"] and all(row["area"] == "ai" for row in ai["items"])
    found = client.get(f"{PREFIX}/admin/flags?q=timers", headers=headers).get_json()
    assert [row["key"] for row in found["items"]] == ["time-tracking"]


@pytest.mark.database
def test_a_schedule_on_a_report_is_refused_while_scheduling_is_off(client, monkeypatch, flags):
    headers = _authenticate(monkeypatch)
    reports = client.get(f"{PREFIX}/api/reports?page_size=1", headers=headers).get_json()
    report = (reports.get("items") or [None])[0]
    if report is None:
        pytest.skip("no seeded report")
    flags.off("report-scheduling")
    refused = client.post(
        f"{PREFIX}/api/reports",
        json={"name": "Never created", "resource_type": report["resource_type"], "schedule": "0 7 * * 1"},
        headers=headers,
    )
    assert refused.status_code == 404
    assert refused.get_json()["feature"] == "report-scheduling"
