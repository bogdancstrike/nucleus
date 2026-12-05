"""Sprints: a backlog, time boxes drawn from it, and how they went (§18).
See docs/architecture/backend/sprints.md."""

from __future__ import annotations

from src.core.utils.facade import lazy

__getattr__, __dir__, __all__ = lazy(__name__, {
    "metrics": ("READ", "MANAGE", "STATES", "CLOSED", "DEFAULT_LENGTH_DAYS", "STEP", "_MIN_GAP", "BACKLOG_LIMIT", "_points", "_sprint", "_scope", "stats"),
    "sprint_summary": ("summary", "card"),
    "reading": ("listing", "detail", "backlog"),
    "sprint_charts": ("burndown", "velocity"),
    "writing": ("create", "update", "remove"),
    "starting": ("start", "snapshot"),
    "sprint_inputs": ("_body", "_capacity", "_check_window", "_audit"),
    "completion": ("complete", "_next_name", "snapshot_active"),
    "ranking": ("place", "_neighbour", "_rank"),
})
