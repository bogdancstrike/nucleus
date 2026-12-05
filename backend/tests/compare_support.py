"""Shared fixtures and helpers for the compare tests."""

from __future__ import annotations

import pytest

from tests.conftest import persona_claims
from src.config import Config


PREFIX = Config.API_PREFIX


TASKS = f"{PREFIX}/api/records/task"


COMPARE = f"{TASKS}/compare"


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr(
        "src.core.auth.tokens.verify_token",
        lambda _token: persona_claims(username, role, sid=f"compare-{username}"),
    )
    return {"Authorization": f"Bearer compare-{username}"}


def _erase(ids: list[str]) -> None:
    from src.core.data.db import session_scope
    from src.models.business import Task
    from src.models.platform import ActivityEntry, AuditLog

    with session_scope() as session:
        for record_id in ids:
            session.query(ActivityEntry).filter(
                ActivityEntry.resource_id == str(record_id)
            ).delete(synchronize_session=False)
            session.query(AuditLog).filter(
                AuditLog.resource_id == str(record_id)
            ).delete(synchronize_session=False)
            session.query(Task).filter(Task.id == record_id).delete(synchronize_session=False)


@pytest.fixture()
def pair(client, monkeypatch):
    """Two tasks that agree about one field and disagree about another."""
    headers = _authenticate(monkeypatch)
    made = []
    for status in ("NEW", "IN_PROGRESS"):
        response = client.post(
            TASKS,
            json={"title": "Compare probe", "status": status, "priority": "HIGH"},
            headers=headers,
        )
        assert response.status_code == 201, response.get_json()
        made.append(response.get_json()["id"])
    try:
        yield made
    finally:
        _erase(made)
