"""What the job top-up counts: how many jobs each status is short, and the highest reference in use."""

from __future__ import annotations

from sqlalchemy import Integer, cast, func
from sqlalchemy import select as _select


def _shortfall(session, guaranteed: int) -> list[tuple[str, int]]:
    """(status, how many short) for every job status, against `guaranteed` retryable jobs."""
    from src.core import vocabulary
    from src.models.platform import BackgroundJob
    from src.services.platform.jobs import NOT_OURS_TO_RETRY

    # Counted two ways, because the console needs two different things and the
    # first version of this only guaranteed the first.
    #
    # *Rows* per status is what the filters need: a status with none is a
    # filter that can never match anything (§76).
    #
    # *Retryable* rows — `attempt < max_attempts` — is what the suite needs,
    # and it is the one that ran dry. A retry spends an attempt irreversibly,
    # so topping up by row count alone kept finding five cancelled jobs and
    # never noticed that none of them could be retried any more. The end-to-end
    # spec then failed on its own guard, which is at least the right failure.
    counted = dict(
        session.execute(
            _select(BackgroundJob.status, func.count()).group_by(BackgroundJob.status)
        ).all()
    )
    fresh = dict(
        session.execute(
            _select(BackgroundJob.status, func.count())
            .where(
                BackgroundJob.attempt < BackgroundJob.max_attempts,
                # The console's own rule, not a looser one. `can_retry` also
                # refuses a kind another screen owns — an export is
                # re-requested on `/exports`, not retried here (§30) — and
                # counting those as "fresh" is how the repair came to report
                # "0 added — every status already has the guaranteed minimum"
                # while three of the queue's four retryable-looking cancelled
                # jobs were exports the console would not touch. A repair that
                # measures a different thing from the guard it exists to
                # satisfy is a repair that reports success and changes nothing.
                BackgroundJob.kind.notin_(tuple(NOT_OURS_TO_RETRY)),
            )
            .group_by(BackgroundJob.status)
        ).all()
    )
    # One invariant, stated once: `guaranteed` jobs per status that
    # are still *within their attempts*. It subsumes the row count, since a
    # fresh job is a row — and guaranteeing only one actionable job made the
    # suite green for exactly one run per repair, because each run spends it.
    return [
        (
            status,
            max(
                guaranteed - int(counted.get(status, 0)),
                guaranteed - int(fresh.get(status, 0)),
            ),
        )
        for status in vocabulary.JOB_STATUS
    ]


def _highest_reference(session) -> int:
    """The highest numeric `JOB-`/`EXP-` reference, so new jobs number past it."""
    from src.models.platform import BackgroundJob

    # Numbered past the highest existing reference — the *reference*, not the
    # row count, which is what this used to read. `reference` is unique in the
    # schema, and a count is only coincidentally related to the highest number
    # in it: exports carry their own `EXP-` prefix (§30) and their records can
    # be removed, so the count can *fall* while `JOB-001034` still exists.
    # `MAX(reference)` per prefix is what `core/utils/naming` prescribes and what
    # every other reference generator in the platform does.
    #
    # Both prefixes, because `background_job` draws its kind and an EXPORT one
    # is numbered `EXP-` from the same index.
    #
    # Only the purely numeric references count, and they are compared as
    # numbers. The task scheduler writes `JOB-W<timestamp>` references, and a
    # string MAX picked one of those ("W" sorts after every digit) — which
    # `sequence_of` reads as 0, so the top-up restarted at JOB-001000 and hit
    # the unique index on the first insert.
    return max(
        int(
            session.scalar(
                _select(
                    func.max(
                        cast(func.substr(BackgroundJob.reference, len(prefix) + 2), Integer)
                    )
                ).where(BackgroundJob.reference.op("~")(f"^{prefix}-[0-9]+$"))
            )
            or 0
        )
        for prefix in ("JOB", "EXP")
    )
