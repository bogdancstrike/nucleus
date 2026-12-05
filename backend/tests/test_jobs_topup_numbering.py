"""`--sync-jobs` numbers past the highest *numeric* job reference."""

from __future__ import annotations

import uuid

from sqlalchemy import delete, func, select

from src.core.data.db import session_scope
from src.models.platform import BackgroundJob
from src.seed import runner
from tests.jobs_support import _job, pytestmark  # noqa: F401


def test_a_scheduler_reference_does_not_restart_the_numbering(monkeypatch):
    """The scheduler writes `JOB-W<timestamp>` references; "W" sorts after
    every digit, so a string MAX read one of those, `sequence_of` made it 0,
    and the top-up inserted `JOB-001000…` straight into the unique index
    (`make e2e` died before running a single spec)."""
    job_id = _job(kind="REPORT", status="CANCELLED", attempt=1, max_attempts=3)
    with session_scope() as session:
        row = session.get(BackgroundJob, job_id)
        row.reference = f"JOB-W9{uuid.uuid4().int % 10**20:020d}"
    # Ask for more than any status holds, so the top-up must insert rows.
    import src.seed.operations as operations

    with session_scope() as session:
        fewest = session.scalar(
            select(func.min(select(func.count()).group_by(BackgroundJob.status)
                            .select_from(BackgroundJob).subquery().c[0]))
        )
    monkeypatch.setattr(operations, "GUARANTEED_PER_STATUS", int(fewest or 0) + 1)
    with session_scope() as session:
        before = set(session.scalars(select(BackgroundJob.id)).all())
        result = runner.sync_jobs(session)
        session.flush()
        added = session.scalars(
            select(BackgroundJob).where(BackgroundJob.id.notin_(before))
        ).all()
        references = {job.reference for job in added}
        session.execute(delete(BackgroundJob).where(BackgroundJob.id.notin_(before)))
    assert result["added"] == len(added) > 0
    assert all(not ref.startswith("JOB-W") for ref in references)
