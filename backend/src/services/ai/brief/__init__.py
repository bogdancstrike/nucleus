"""The personal daily brief on Home (§45).
See docs/architecture/backend/brief.md."""

from __future__ import annotations

from src.core.utils.facade import lazy

__getattr__, __dir__, __all__ = lazy(__name__, {
    "gathering": ("SOURCES", "gather"),
    "brief_items": ("FEATURE", "MAX_ITEMS", "Brief", "plural", "_when"),
    "work_sources": ("_OPEN_TASK", "_CLOSED_TICKET", "_task_rows", "acknowledgements", "sla", "tasks", "invitations"),
    "inbox_sources": ("mentions", "mail", "notifications"),
    "habits": ("habits",),
    "composing": ("PROMPT", "_fallback", "_item", "_from_model", "_serialise", "get"),
})
