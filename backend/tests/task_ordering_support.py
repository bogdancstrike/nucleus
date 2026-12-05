"""Shared fixtures and helpers for the task ordering tests."""

from __future__ import annotations

from sqlalchemy import select

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


#: A lane the seeded board barely uses, so the cards made here are easy to find.
LANE = "CANCELLED"


def _authenticate(monkeypatch, username: str = "admin", role: str = "administrator"):
    monkeypatch.setattr(
        "src.core.auth.tokens.verify_token",
        lambda _token: persona_claims(username, role, sid=f"ordering-{username}"),
    )
    return {"Authorization": f"Bearer ordering-{username}"}


def _task(client, headers, title: str) -> dict:
    made = client.post(
        f"{PREFIX}/api/records/task", json={"title": title, "status": "NEW"}, headers=headers
    )
    assert made.status_code == 201, made.get_data(as_text=True)
    return made.get_json()


def _place(client, headers, task_id, **body):
    return client.post(f"{PREFIX}/api/tasks/{task_id}/place", json=body, headers=headers)


def _lane(client, headers, ids: set[str]) -> list[str]:
    """The lane in board order, narrowed to the cards this test made."""
    response = client.post(
        f"{PREFIX}/api/explorer/query",
        headers=headers,
        json={
            "resource_type": "task", "filters": {"status": LANE},
            "columns": ["reference", "board_position"], "sort": "board_position",
            "order": "asc", "page": 1, "page_size": 200,
        },
    )
    assert response.status_code == 200, response.get_data(as_text=True)
    return [item["id"] for item in response.get_json()["items"] if item["id"] in ids]


def _ranks(ids) -> dict[str, float]:
    from src.core.data.db import session_scope
    from src.models.business import Task

    with session_scope() as session:
        rows = session.scalars(select(Task).where(Task.id.in_(list(ids)))).all()
        return {str(row.id): float(row.board_position) for row in rows}
