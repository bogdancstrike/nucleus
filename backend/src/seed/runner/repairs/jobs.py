"""Topping up the job fixtures the end-to-end suite spends."""

from __future__ import annotations

from src.seed.runner.repairs.job_counts import _highest_reference, _shortfall


def sync_jobs(session) -> dict[str, int]:
    """Top every job status up to `GUARANTEED_PER_STATUS`, additively.

    The fifth of these repairs, and the one to run when the end-to-end suite
    starts complaining that nothing is queued. `JOB_STATUS` is what
    `/admin/jobs` builds its filters from, and RETRYING is weighted at 0.04 —
    so at the small scale the draw leaves it empty about half the time and the
    console offers a filter that can never match anything (§76). The suite then
    *spends* these: it retries a job and cancels another, and a retry spends an
    attempt irreversibly, so the states drain with use.

    One invariant: `GUARANTEED_PER_STATUS` jobs per status that the console can
    actually *retry*. Stated that way because it subsumes the row count — a
    retryable job is a row — and because the two things it guarantees are what
    the console and the suite each need: no filter that can never match, and
    something left to retry. Counting rows alone kept finding five cancelled
    jobs and never noticing every one had spent its attempts; then counting
    `attempt < max_attempts` alone counted three *exports*, which this console
    does not retry at all (§30). Both times the repair reported success and
    changed nothing, which is the failure mode to watch for here: the count has
    to be of the same thing the guard checks.

    Additive by construction: it counts what is there and inserts only what is
    short. Never edits an existing job, because a job's status and its attempt
    count are a *record of what happened*, and rewriting either would be the
    repair telling a lie about history.
    """
    from sqlalchemy import select as _select

    from src.core.utils.clock import now
    from src.models.identity import User
    from src.models.platform import ScheduledTask
    from src.seed.operations import background_job
    from src.seed.support import Rng

    anchor = now()
    # Seeded from the clock for the same reason `sync_mailboxes` is: a fixed
    # seed regenerates the same UUIDs, so a second run collides with the rows
    # the first one wrote.
    rng = Rng(int(anchor.timestamp() * 1000), anchor).derive("jobs-topup")

    from src.seed.operations import GUARANTEED_PER_STATUS

    wanted = _shortfall(session, GUARANTEED_PER_STATUS)
    missing = [(status, short) for status, short in wanted if short > 0]
    if not missing:
        return {"added": 0, "statuses": 0}

    users = session.scalars(_select(User).where(User.deleted_at.is_(None)).limit(50)).all()
    tasks = session.scalars(_select(ScheduledTask).limit(20)).all()
    highest = _highest_reference(session)

    offset = 0
    for status, short in missing:
        for _ in range(short):
            session.add(
                background_job(
                    rng,
                    index=highest + offset + 1000,
                    status=status,
                    users=list(users),
                    scheduled_tasks=list(tasks),
                    # Below `max_attempts`, so what this adds is something the
                    # console can actually act on.
                    fresh=True,
                )
            )
            offset += 1

    return {"added": offset, "statuses": len(missing)}
