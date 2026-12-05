"""Repairs for the platform's own tables: schema, settings, health, jobs and flags.

Each is idempotent: it adds what a database seeded before the feature is missing."""

from __future__ import annotations

from src.core.data.db import session_scope
from src.seed import runner


def sync_schema(args, engine) -> int:
    """--sync-schema."""
    # Additive only. A column that cannot be added without deciding what
    # existing rows get is reported rather than guessed at.
    added = runner.sync_schema(engine)
    for item in added:
        print(f"  + {item.table}.{item.column}")
    blocked = runner.schema_drift(engine)
    for item in blocked:
        print(f"  ! {item}")
    if not added:
        print("database already matches the model")
    else:
        tables = sum(1 for item in added if not item.column)
        columns = len(added) - tables
        parts = [f"{tables} table(s) created"] if tables else []
        parts += [f"{columns} column(s) added"] if columns else []
        print(", ".join(parts))
    if not blocked:
        # A database whose schema now matches the models is a database at
        # the latest revision, and saying so is what stops the first
        # `make migrate` on it from trying to create every table again.
        # Only ever *recorded*, never assumed: `stamp_head` refuses a
        # database that already carries a revision.
        stamped = runner.stamp_head(engine)
        if stamped:
            print(f"recorded schema revision {stamped}")
    return 1 if blocked else 0


def sync_settings(args, engine) -> int:
    """--sync-settings."""
    # What an ordinary deploy needs: the catalogue gains a setting, or an
    # existing one gains a type and a range, and seeding refuses to touch a
    # populated database. Chosen values survive; a value that no longer
    # fits its own declaration is reset, and counted separately.
    with session_scope() as session:
        result = runner.sync_settings(session)
    print(
        f"{result['added']} added, {result['updated']} updated"
        + (f", {result['reset']} reset to the new default" if result["reset"] else "")
    )
    return 0


def sync_health(args, engine) -> int:
    """--sync-health."""
    # The history column was seeded with twenty-four points, which is one
    # day — so the 7d and 30d windows on `/admin/health` drew nothing on a
    # database seeded before this. An *edit*, and safe for the same reason
    # `--sync-org` is: nothing here is a decision anybody made.
    with session_scope() as session:
        result = runner.sync_health(session)
    print(
        f"{result['extended']} services given {result['points']} points of history"
        if result["extended"]
        else "every service already has a month of history"
    )
    return 0


def sync_jobs(args, engine) -> int:
    """--sync-jobs."""
    # `JOB_STATUS` is what `/admin/jobs` builds its filters from, and
    # RETRYING is weighted low enough that a small scale often leaves it
    # empty — a filter that can never match anything (§76). Additive: it
    # never edits an existing job, because a job's status is a record of
    # what happened.
    with session_scope() as session:
        result = runner.sync_jobs(session)
    print(
        f"{result['added']} added"
        + (
            f" covering {result['statuses']} statuses"
            if result["added"]
            else " — every status already has the guaranteed minimum"
        )
    )
    return 0


def sync_flags(args, engine) -> int:
    """--sync-flags, --reset-flags."""
    # A rollout percentage is how a team ships something gradually, and the
    # seed was applying one to finished features — so `/dashboards` was
    # missing from the navigation of every demo persona (§27). Only ever
    # turns one *on*: somebody who switched a flag off made a decision.
    with session_scope() as session:
        result = runner.sync_flags(session, reset=args.reset_flags)
    print(
        f"flags: {result['created']} created, {result['reset']} reset to default, "
        f"{result['relabelled']} relabelled, {result['removed']} retired "
        f"({result['checked']} in the catalogue)"
    )
    return 0
