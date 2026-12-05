"""Repairs for analytics: records, reports, dashboards, report documents, insights, saved searches, the assistant.

Each is idempotent: it adds what a database seeded before the feature is missing."""

from __future__ import annotations

from src.core.data.db import session_scope
from src.seed import runner


def sync_analytics(args, engine) -> int:
    """--sync-analytics."""
    # Records & analytics (§12, §13, §17, §22, §25) for a database seeded
    # before them: idempotent — each part adds only what is missing.
    from src.seed import records_analytics

    with session_scope() as session:
        result = records_analytics.populate(session)
    print(", ".join(f"{count} {name.replace('_', ' ')}" for name, count in result.items()))
    return 0


def sync_reports(args, engine) -> int:
    """--sync-reports."""
    # Every report seeded before the generator derived its columns from
    # the declarations names a column that does not exist, and `--check`
    # reports them. This is the way out that is not a destructive reseed.
    with session_scope() as session:
        result = runner.sync_reports(session)
    print(
        f"{result['repaired']} report(s) repaired"
        + (f", {result['orphaned']} on a dataset that no longer exists" if result["orphaned"] else "")
    )
    return 0


def sync_dashboards(args, engine) -> int:
    """--sync-dashboards."""
    from src.seed import dashboard_periods

    with session_scope() as session:
        result = dashboard_periods.sync(session)
    print(f"{result['dashboards']} dashboard periods and {result['widgets']} widget periods reset")
    return 0


def sync_report_documents(args, engine) -> int:
    """--sync-report-documents."""
    # Additive and by owner + name: a document already there is left alone.
    from src.seed import report_documents as report_documents_seed

    with session_scope() as session:
        result = report_documents_seed.seed(session)
    print(f"{result['documents']} report documents added")
    return 0


def sync_insights(args, engine) -> int:
    """--sync-insights."""
    from src.seed import insights as insights_seed

    with session_scope() as session:
        result = insights_seed.seed(session)
    print(f"{result['insights']} insights and {result['widgets']} dashboard widget added")
    return 0


def sync_searches(args, engine) -> int:
    """--sync-searches."""
    # A saved search whose filters name a field no dataset declares is a
    # filter that narrows nothing — invisible until the entity lists could
    # apply one (§46). And a dataset whose saved searches all carry
    # condition trees has a views menu that can only link elsewhere, so the
    # six list views are added if they are missing. Additive, idempotent.
    with session_scope() as session:
        result = runner.sync_searches(session)
    print(
        f"{result['cleaned']} saved search(es) had unusable filter keys removed, "
        f"{result['added']} list view(s) added"
    )
    return 0


def sync_assistant(args, engine) -> int:
    """--sync-assistant."""
    # Additive: a persona's conversation with the same title is left alone.
    from src.seed import assistant as assistant_seed

    with session_scope() as session:
        result = assistant_seed.seed(session)
    print(f"{result['conversations']} assistant conversations and {result['messages']} messages added")
    return 0
