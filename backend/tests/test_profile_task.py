"""A person's own page, and a colleague's (§40, §41): profile task."""

from __future__ import annotations

import pytest

from tests.profile_support import MINE, PREFIX, _authenticate  # noqa: F401


@pytest.mark.cache
@pytest.mark.database
def test_finishing_a_task_shows_up_on_the_page_immediately(client, monkeypatch):
    """The analytics are cached, and a write is what makes them stale.

    A profile behind a timer would tell the person who just finished a task
    that they have not — and they are the one reader guaranteed to look.
    """
    from src.core.data.db import session_scope
    from src.models.business import Task
    from src.models.platform import ActivityEntry, AuditLog

    headers = _authenticate(monkeypatch)
    mine = client.get(MINE, headers=headers).get_json()
    identifier = mine["user"]["id"]

    def done() -> int:
        body = client.get(MINE, headers=headers).get_json()
        return next(stat["value"] for stat in body["stats"] if stat["key"] == "done_tasks")

    before = done()
    # Cached now: without this the assertion below could pass on a page that
    # never cached anything.
    assert done() == before

    created = client.post(
        f"{PREFIX}/api/records/task",
        json={"title": "Profile analytics probe", "status": "NEW", "assignee_id": identifier},
        headers=headers,
    )
    assert created.status_code == 201, created.get_json()
    task_id = created.get_json()["id"]

    try:
        assert client.put(
            f"{PREFIX}/api/records/task/{task_id}", json={"status": "DONE"}, headers=headers
        ).status_code == 200
        assert done() == before + 1
    finally:
        with session_scope() as session:
            session.query(ActivityEntry).filter(
                ActivityEntry.resource_id == task_id
            ).delete(synchronize_session=False)
            session.query(AuditLog).filter(AuditLog.resource_id == task_id).delete(
                synchronize_session=False
            )
            session.query(Task).filter(Task.id == task_id).delete(synchronize_session=False)
