"""Data Explorer HTTP contract: auth, SQL queries and saved visibility: explorer insights relationships."""

from __future__ import annotations

from uuid import uuid4

import pytest
from sqlalchemy import func, select

from tests.explorer_support import PREFIX, _authenticate  # noqa: F401


@pytest.mark.database
def test_an_inbound_relation_is_counted_in_full_and_sampled(client, monkeypatch):
    from src.core.data.db import session_scope
    from src.models.business import Project, Task

    headers = _authenticate(monkeypatch)
    with session_scope() as session:
        project_id = session.scalars(
            # Live and ordered, for the reason above.
            select(Task.project_id)
            .where(Task.project_id.is_not(None), Task.deleted_at.is_(None))
            .order_by(Task.created_at.asc())
            .limit(1)
        ).one()
        expected = session.scalar(
            select(func.count()).select_from(Task).where(
                Task.project_id == project_id, Task.deleted_at.is_(None)
            )
        )
        assert session.get(Project, project_id) is not None

    response = client.get(
        f"{PREFIX}/api/relationships/project/{project_id}?sample=2", headers=headers
    )

    tasks = next(
        group for group in response.get_json()["groups"] if group["relation"] == "tasks.project_id"
    )
    assert tasks["total"] == expected
    assert len(tasks["items"]) == min(2, expected)
    assert tasks["has_more"] is (expected > 2)


@pytest.mark.database
def test_relationships_refuse_an_unknown_dataset_or_a_missing_record(client, monkeypatch):
    headers = _authenticate(monkeypatch)

    unknown = client.get(f"{PREFIX}/api/relationships/secrets/{uuid4()}", headers=headers)
    missing = client.get(f"{PREFIX}/api/relationships/task/{uuid4()}", headers=headers)

    assert unknown.status_code == 400
    assert missing.status_code == 404


def test_relationships_require_a_token(client):
    assert client.get(f"{PREFIX}/api/relationships/task/{uuid4()}").status_code == 401
