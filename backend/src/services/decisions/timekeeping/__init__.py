"""Time tracking (§50): a timer, entries, the week grid, timesheets for approval, reports and export.
See docs/architecture/backend/timekeeping.md."""

from __future__ import annotations

from src.core.utils.facade import lazy

__getattr__, __dir__, __all__ = lazy(__name__, {
    "common": ("TRACK", "APPROVE", "LOCKED", "MAX_ENTRY_MINUTES", "week_start", "_day", "_moment", "_minutes", "_person_for", "_sheet", "_refuse_if_locked"),
    "entry_rows": ("SUBJECT_TYPES", "subject_info", "_link", "serialize"),
    "timer": ("_running", "current", "_close", "start", "stop"),
    "entries": ("listing",),
    "entry_writes": ("_load", "_owned", "_apply_times", "create", "update", "delete"),
    "weekly": ("_sheet_body", "week"),
    "cell_writes": ("set_cell",),
    "timesheets": ("submit_week",),
    "approval_hooks": ("_apply_timesheet", "_withdraw_timesheet", "_describe_timesheet"),
    "team_view": ("team",),
    "reports": ("GROUPS", "_report_clauses", "report"),
    "report_export": ("EXPORT_COLUMNS", "export"),
    "subject_totals": ("subjects", "on_subject"),
})
