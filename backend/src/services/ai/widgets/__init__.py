"""The AI dashboard widgets' model calls (§41): a briefing on the widgets beside it, and a chart composed once.
See docs/architecture/backend/dashboards.md."""

from __future__ import annotations

from src.core.utils.facade import lazy

__getattr__, __dir__, __all__ = lazy(__name__, {
    "briefing": ("brief", "clean_facts", "FEATURE_BRIEF"),
    "programs": ("compose", "extract_program", "FEATURE_CHART"),
})
