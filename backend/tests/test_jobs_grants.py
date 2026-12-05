"""The background job queue (§23): jobs grants."""

from __future__ import annotations

from sqlalchemy import select

from src.core.data.db import session_scope
from tests.jobs_support import (  # noqa: F401
    JOBS,
    _authenticate,
    _job,
    _read,
    pytestmark,
)


def test_a_grant_is_audited_and_recorded_on_the_job(client, monkeypatch):
    """Raising a retry limit is a decision somebody made about real work, so it
    leaves a trace in both places an operator would look."""
    headers = _authenticate(monkeypatch)
    job_id = _job(status="FAILED", attempt=3, max_attempts=3)
    client.put(f"{JOBS}/{job_id}/attempts", headers=headers, json={"max_attempts": 5})

    detail = _read(client, headers, job_id)
    assert any("limit raised to 5" in line["message"] for line in detail["log_lines"])

    from src.models.platform import AuditLog

    with session_scope() as session:
        row = session.scalar(
            select(AuditLog)
            .where(
                AuditLog.resource_type == "background_job",
                AuditLog.resource_id == job_id,
            )
            .order_by(AuditLog.occurred_at.desc())
        )
    assert row is not None
    assert row.state_before["max_attempts"] == 3
    assert row.state_after["max_attempts"] == 5


def test_granting_needs_jobs_manage(client, monkeypatch):
    job_id = _job(status="FAILED", attempt=3, max_attempts=3)
    headers = _authenticate(monkeypatch, "analyst", "analyst")
    answer = client.put(f"{JOBS}/{job_id}/attempts", headers=headers, json={"max_attempts": 5})
    assert answer.status_code == 403
