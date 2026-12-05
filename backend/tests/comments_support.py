"""Shared fixtures and helpers for the comments tests."""

from __future__ import annotations

import pytest

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


COMMENTS = f"{PREFIX}/api/comments"


TASKS = f"{PREFIX}/api/records/task"


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr(
        "src.core.auth.tokens.verify_token",
        lambda _token: persona_claims(username, role, sid=f"comments-{username}"),
    )
    return {"Authorization": f"Bearer comments-{username}"}


def _erase_task(record_id: str) -> None:
    from src.core.data.db import session_scope
    from src.models.business import Task
    from src.models.content import Comment
    from src.models.platform import ActivityEntry

    with session_scope() as session:
        session.query(Comment).filter(
            Comment.resource_type == "task", Comment.resource_id == str(record_id)
        ).delete(synchronize_session=False)
        session.query(ActivityEntry).filter(
            ActivityEntry.resource_type == "task", ActivityEntry.resource_id == str(record_id)
        ).delete(synchronize_session=False)
        session.query(Task).filter(Task.id == record_id).delete(synchronize_session=False)


@pytest.fixture()
def task(client, monkeypatch):
    """A scratch task to talk about, removed with its conversation."""
    headers = _authenticate(monkeypatch)
    created = client.post(TASKS, json={"title": "Comment fixture"}, headers=headers)
    assert created.status_code == 201, created.get_json()
    record = created.get_json()
    try:
        yield record
    finally:
        _erase_task(record["id"])
