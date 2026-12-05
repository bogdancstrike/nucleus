"""Repairs for work and automation: workflows, automations, planning, approvals, developer clients, onboarding.

Each is idempotent: it adds what a database seeded before the feature is missing."""

from __future__ import annotations

from src.core.data.db import session_scope
from src.seed import runner


def sync_workflows(args, engine) -> int:
    """--sync-workflows."""
    # The visual workflow builder (§49) for a database seeded before it.
    from src.seed import workflows

    with session_scope() as session:
        result = workflows.populate(session)
    print(", ".join(f"{count} {name}" for name, count in result.items()))
    return 0


def sync_automations(args, engine) -> int:
    """--sync-automations."""
    # The report repair's sibling (§49). A rule watching a dataset that
    # does not exist is paused rather than left claiming to be live: a
    # monitor that cannot look reports quiet, which is indistinguishable
    # from good news.
    with session_scope() as session:
        result = runner.sync_automations(session)
    print(
        f"{result['repaired']} automation(s) repaired"
        + (f", {result['paused']} paused for want of a dataset" if result["paused"] else "")
    )
    return 0


def sync_planning(args, engine) -> int:
    """--sync-planning."""
    # Work planning (§18) for a database seeded before it existed:
    # idempotent — the structure is added once, the fill-ins only touch
    # what is empty.
    from src.seed import planning

    with session_scope() as session:
        result = planning.populate(session)
    print(", ".join(f"{count} {name.replace('_', ' ')}" for name, count in result.items()))
    return 0


def sync_approvals(args, engine) -> int:
    """--sync-approvals, --sync-time, --sync-sla, --sync-forms."""
    # Time & decisions for a database seeded before it existed. Additive and
    # idempotent: each part is skipped when its rows are already there.
    from src.seed import decisions

    with session_scope() as session:
        for flag, step in (("sync_sla", decisions.populate_sla),
                           ("sync_approvals", decisions.populate_approvals),
                           ("sync_time", decisions.populate_time),
                           ("sync_forms", decisions.populate_forms)):
            if getattr(args, flag):
                result = step(session)
                print(f"{flag[5:]}: " + ", ".join(f"{count} {name}" for name, count in result.items()))
    return 0


def sync_developers(args, engine) -> int:
    """--sync-developers."""
    from src.seed import developers as feature_seed

    with session_scope() as session:
        result = feature_seed.populate(session)
    print(", ".join(f"{count} {name.replace('_', ' ')}" for name, count in result.items()))
    return 0


def sync_onboarding(args, engine) -> int:
    """--sync-onboarding."""
    from src.seed import onboarding as feature_seed

    with session_scope() as session:
        result = feature_seed.populate(session)
    print(", ".join(f"{count} {name.replace('_', ' ')}" for name, count in result.items()))
    return 0
