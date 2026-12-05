"""Seeded scheduled tasks, job errors and feature flags."""

from __future__ import annotations

from src.core.runtime.feature_catalogue import FEATURES as _CATALOGUE


JOB_ERRORS: tuple[str, ...] = (
    "Upstream timed out after 30s",
    "Row 412: customer code does not exist",
    "Permission denied writing to the export volume",
    "Connection reset by the mail relay",
    "Statement timeout while aggregating orders",
)


#: (code, name, cron, kind)
SCHEDULED_TASKS: tuple[tuple[str, str, str, str], ...] = (
    ("nightly-export", "Nightly data export", "0 2 * * *", "EXPORT"),
    ("audit-retention", "Audit log retention sweep", "30 3 * * 0", "MAINTENANCE"),
    ("session-cleanup", "Expire stale sessions", "*/15 * * * *", "MAINTENANCE"),
    ("digest-email", "Daily notification digest", "0 7 * * 1-5", "EMAIL"),
    ("search-reindex", "Rebuild the search index", "0 4 * * *", "REINDEX"),
    ("kpi-rollup", "Dashboard KPI roll-up", "*/10 * * * *", "REPORT"),
    ("invoice-sync", "Sync invoices from finance", "0 */6 * * *", "SYNC"),
    ("device-health", "Poll device health", "*/5 * * * *", "SYNC"),
    ("storage-sweep", "Reclaim orphaned files", "0 1 * * 6", "MAINTENANCE"),
    ("alert-evaluation", "Evaluate alert rules", "*/15 * * * *", "MAINTENANCE"),
)


NAVIGATION_FLAGS: frozenset[str] = frozenset(f.key for f in _CATALOGUE if f.default_on)


#: (key, name, description, stage, experimental) — derived from the catalogue,
#: which is the single source of truth for what flags exist.
FEATURE_FLAGS: tuple[tuple[str, str, str, str, bool], ...] = tuple(
    (f.key, f.name, f.description, f.stage, f.experimental) for f in _CATALOGUE
)
