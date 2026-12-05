"""The seed runner: schema, writing, verification and the idempotent repairs.
See docs/architecture/backend/modules/seed-runner.md."""

from __future__ import annotations

from src.core.utils.facade import lazy

__getattr__, __dir__, __all__ = lazy(__name__, {
    "schema": ("INSERT_ORDER", "DEFERRED_LINKS", "bootstrap_schema", "schema_drift", "sync_schema"),
    "schema_state": ("stamp_head", "drop_schema", "is_seeded"),
    "checks.drift": ("_headcount_drift", "_tags_out_of_step"),
    "writing": ("generate", "write", "run"),
    "checks.verification": ("verify",),
    "repairs.storage": ("sync_files", "sync_exports", "sync_imports"),
    "repairs.automations": ("sync_automations",),
    "repairs.automation_shapes": ("_derived_condition", "_repaired_action"),
    "repairs.activity": ("sync_activity",),
    "repairs.health": ("sync_health", "HEALTH_STALE_AFTER", "_history_is_stale"),
    "repairs.mail": ("sync_mailboxes",),
    "repairs.jobs": ("sync_jobs",),
    "repairs.settings": ("sync_settings", "_fits"),
    "checks.compile_drift": ("_unrunnable_reports", "_unrunnable_automations"),
    "repairs.searches": ("sync_searches",),
    "repairs.tags": ("sync_tags",),
    "repairs.favorites": ("sync_favorites",),
    "repairs.reports": ("sync_reports",),
    "repairs.sessions": ("sync_sessions",),
    "repairs.org": ("sync_org", "sync_roles"),
    "repairs.flags": ("sync_flags", "sync_preferences"),
})
