"""The calendar (§21): events and recurring series, expanded into a window.
See docs/architecture/backend/calendar.md."""

from __future__ import annotations

from src.core.utils.facade import lazy

__getattr__, __dir__, __all__ = lazy(__name__, {
    "recurrence": ("VIEW", "MANAGE", "MAX_WINDOW_DAYS", "_moment", "_involves", "_response_of"),
    "expansion": ("MAX_OCCURRENCES", "Occurrence", "_expand", "_expand_single"),
    "series_rules": ("WEEKDAYS", "_WEEKDAY_INDEX", "_weekdays", "_series"),
    "window_view": ("window", "_window_bounds"),
    "window_extras": ("_clashes", "_counts"),
    "events": ("get", "create", "update", "remove", "_with_organiser"),
    "responses": ("respond",),
    "event_access": ("_event", "_require_organiser"),
    "validation": ("_times", "_recurrence", "_reminder", "_SCHEMA", "_validated"),
    "participant_rules": ("_validated_participants", "_validated_recurrence", "_optional_moment", "_whole"),
    "serializers": ("_occurrence", "_serialize", "_can_edit"),
    "rule_sentences": ("_audit_state", "describe", "_ordinal", "_list"),
})
