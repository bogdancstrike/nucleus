"""Shared fixtures and helpers for the record writes tests."""

from __future__ import annotations

import pytest

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


TASKS = f"{PREFIX}/api/records/task"


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr(
        "src.core.auth.tokens.verify_token",
        lambda _token: persona_claims(username, role, sid=f"writes-{username}"),
    )
    return {"Authorization": f"Bearer writes-{username}"}


def _erase(record_id: str) -> None:
    """Take a scratch record out of the dataset for good.

    A hard delete rather than the API's soft one: a soft-deleted row still
    occupies its `reference`, and a suite that runs fifty times leaves fifty
    invisible tasks behind.
    """
    from src.core.data.db import session_scope
    from src.models.business import Task
    from src.models.platform import ActivityEntry

    with session_scope() as session:
        session.query(ActivityEntry).filter(
            ActivityEntry.resource_type == "task",
            ActivityEntry.resource_id == str(record_id),
        ).delete(synchronize_session=False)
        session.query(Task).filter(Task.id == record_id).delete(synchronize_session=False)


@pytest.fixture()
def scratch_task(client, monkeypatch):
    """A task this test owns, created through the API and removed afterwards."""
    headers = _authenticate(monkeypatch)
    response = client.post(
        TASKS, json={"title": "Scratch task", "status": "NEW", "priority": "HIGH"},
        headers=headers,
    )
    assert response.status_code == 201, response.get_json()
    record = response.get_json()
    try:
        yield record
    finally:
        _erase(record["id"])


def _field(body: dict, name: str):
    return next(field["value"] for field in body["fields"] if field["name"] == name)
