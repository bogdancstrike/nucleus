"""Condition → action automation (§49): workflows actions end to end."""

from __future__ import annotations

from sqlalchemy import select

from src.core.data.db import session_scope
from tests.workflows_support import (  # noqa: F401
    RULES,
    _authenticate,
    _rule,
    pytestmark,
)


def test_the_list_counts_what_is_enabled_over_the_whole_table(client, monkeypatch):
    """Computed where the rows are, not over the page (§71)."""
    headers = _authenticate(monkeypatch)
    _rule(client, headers, name="One that is on", enabled=True)
    _rule(client, headers, name="One that is off", enabled=False)

    answer = client.get(RULES, headers=headers).get_json()
    assert answer["counts"]["total"] >= 2
    assert answer["counts"]["enabled"] < answer["counts"]["total"]


def test_writing_an_automation_is_audited(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    rule = _rule(client, headers)

    from src.models.platform import AuditLog

    with session_scope() as session:
        entry = session.scalars(
            select(AuditLog)
            .where(AuditLog.resource_type == "alert_rule", AuditLog.resource_id == rule["id"])
            .order_by(AuditLog.occurred_at.desc())
        ).first()
    assert entry is not None
    assert entry.action == "automation.create"
    # The audit keeps the parts somebody argues about afterwards.
    assert entry.state_after["condition_text"] == rule["condition_text"]
    assert entry.state_after["actions"]
