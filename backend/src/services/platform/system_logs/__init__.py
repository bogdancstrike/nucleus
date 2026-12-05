"""The system log viewer (§22): what the platform has been doing, and why.
See docs/architecture/backend/logs.md."""

from __future__ import annotations

from src.core.utils.facade import lazy

__getattr__, __dir__, __all__ = lazy(__name__, {
    "log_filters": ("PERMISSION", "MAX_RELATED", "MAX_TAIL", "_at_least", "_apply_severity"),
    "log_catalogue": ("_fields", "DEFAULT_COLUMNS", "_statement", "summarise", "catalogue", "_retention"),
    "log_reads": ("listing",),
    "log_tail": ("tail", "entry", "_related", "prune"),
})
