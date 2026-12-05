"""A record's timeline is that record's history, not a way round `audit.view`."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from src.core.data.db import session_scope
from tests.personas import PREFIX, as_each

pytestmark = pytest.mark.database

TIMELINE = f"{PREFIX}/api/audit/timeline"


def _one(model):
    with session_scope() as session:
        return str(session.scalars(select(model.id).limit(1)).one())


def _username(username: str) -> str:
    from src.models.identity import User

    with session_scope() as session:
        return str(session.scalars(select(User.id).where(User.username == username)).one())


@pytest.mark.parametrize("resource_type", ["group", "api_client", "session", "security_event", "dashboard",
                                           "report_document", "system_setting", "feature_flag"])
def test_a_viewer_cannot_read_the_ledger_through_the_timeline(client, monkeypatch, resource_type):
    headers = as_each(monkeypatch)
    answer = client.get(
        TIMELINE, query_string={"resource_type": resource_type,
                                "resource_id": "00000000-0000-0000-0000-000000000001"},
        headers=headers("user"),
    )
    assert answer.status_code == 403
    # An auditor still can.
    assert client.get(
        TIMELINE, query_string={"resource_type": resource_type,
                                "resource_id": "00000000-0000-0000-0000-000000000001"},
        headers=headers("admin"),
    ).status_code == 200


def test_a_user_history_is_for_account_managers_and_the_person(client, monkeypatch):
    headers = as_each(monkeypatch)
    admin = _username("admin")
    assert client.get(TIMELINE, query_string={"resource_type": "user", "resource_id": admin},
                      headers=headers("user")).status_code == 403
    assert client.get(TIMELINE, query_string={"resource_type": "user", "resource_id": _username("user")},
                      headers=headers("user")).status_code == 200
    assert client.get(TIMELINE, query_string={"resource_type": "user", "resource_id": admin},
                      headers=headers("manager")).status_code == 200


def test_a_record_history_and_its_thread_stay_readable(client, monkeypatch):
    from src.models.business import Ticket

    headers = as_each(monkeypatch)
    ticket = _one(Ticket)
    body = client.get(
        TIMELINE, query_string={"resource_type": "ticket", "resource_id": ticket, "thread": "true"},
        headers=headers("user"),
    )
    assert body.status_code == 200
    # Neighbours a viewer may not read the history of (people, organisations)
    # are left out of the thread rather than merged in.
    kinds = {item["resource_type"] for item in body.get_json()["subjects"]}
    assert "user" not in kinds


def test_a_private_card_history_is_hidden_from_who_cannot_see_the_card(client, monkeypatch, app):
    from src.services.platform.audit import timeline_view

    headers = as_each(monkeypatch)
    missing = "00000000-0000-0000-0000-000000000002"
    for kind in ("kanban_card", "calendar_event"):
        assert client.get(TIMELINE, query_string={"resource_type": kind, "resource_id": missing},
                          headers=headers("user")).status_code == 403
    from tests.personas import principal

    with session_scope() as session:
        assert timeline_view._may_read_history(session, "contract", missing, principal(app, "user"))
        assert not timeline_view._may_read_history(session, "alert_rule", missing, principal(app, "user"))
