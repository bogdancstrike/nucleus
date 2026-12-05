"""The activity feed shows a reader the records they may open, not the ledger."""

from __future__ import annotations

import pytest

from tests.personas import PREFIX, as_each

pytestmark = pytest.mark.database

LEDGER_ONLY = {"feature_flag", "user", "group", "api_client", "api_credential", "session",
               "security_event", "dashboard", "kanban_board", "system_setting", "integration"}


def _plant(app, resource_type: str):
    from src.core.utils.clock import now
    from src.core.data.db import session_scope
    from src.models.platform import ActivityEntry
    from tests.personas import principal

    admin = principal(app, "admin")
    with session_scope() as session:
        session.add(ActivityEntry(
            occurred_at=now(), kind="RECORD", action="CREATE", actor_id=admin.user_id,
            actor_label="probe", resource_type=resource_type, resource_id="probe",
            resource_label=f"secret {resource_type}", summary="probe",
            organization_id=admin.organization_id,
        ))


def test_a_viewer_sees_only_record_activity(app, client, monkeypatch):
    _plant(app, "api_client")
    _plant(app, "ticket")
    headers = as_each(monkeypatch)
    seen = client.get(f"{PREFIX}/api/activity", query_string={"page_size": 200},
                      headers=headers("user")).get_json()
    kinds = {item["resource_type"] for item in seen["items"]}
    assert not kinds & LEDGER_ONLY
    assert "ticket" in kinds
    everything = client.get(f"{PREFIX}/api/activity", query_string={"page_size": 200},
                            headers=headers("admin")).get_json()
    assert "api_client" in {item["resource_type"] for item in everything["items"]}


def test_the_dashboard_strip_is_filtered_per_reader(app, client, monkeypatch):
    _plant(app, "feature_flag")
    headers = as_each(monkeypatch)
    strip = client.get(f"{PREFIX}/dashboard/summary", headers=headers("user")).get_json()["activity"]
    assert not {item["resource_type"] for item in strip} & LEDGER_ONLY
    admin_strip = client.get(f"{PREFIX}/dashboard/summary", headers=headers("admin")).get_json()["activity"]
    assert "feature_flag" in {item["resource_type"] for item in admin_strip}
