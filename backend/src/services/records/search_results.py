"""Shaping search hits: snippets, field labels and per-dataset limits."""

from __future__ import annotations

from src.core.http.errors import ValidationError
from src.services.records.explorer import Resource


#: Per dataset. The reader is looking for one record, not reading a report.
DEFAULT_PER_RESOURCE = 5


MAX_PER_RESOURCE = 25


def _field_label(resource: Resource, name: str | None) -> str:
    spec = resource.fields.by_name.get(str(name or ""))
    return spec.title if spec else ""


#: Enough context around a hit to recognise it, short enough for one line.
SNIPPET_WIDTH = 140


def _snippet(value: str, term: str) -> str:
    """The matched text, cut around the term rather than from the start.

    A description truncated at 140 characters usually stops before the word
    somebody searched for, which is the one word the snippet exists to show.
    """
    if len(value) <= SNIPPET_WIDTH:
        return value
    at = value.lower().find(term.lower())
    if at < 0:
        return value[:SNIPPET_WIDTH].rstrip() + "…"
    start = max(0, at - SNIPPET_WIDTH // 3)
    end = min(len(value), start + SNIPPET_WIDTH)
    return ("…" if start else "") + value[start:end].strip() + ("…" if end < len(value) else "")


def _per_resource(args) -> int:
    raw = args.get("per_resource", DEFAULT_PER_RESOURCE)
    try:
        value = int(raw)
    except (TypeError, ValueError) as exc:
        raise ValidationError("per_resource must be an integer") from exc
    if value < 1 or value > MAX_PER_RESOURCE:
        raise ValidationError(f"per_resource must be between 1 and {MAX_PER_RESOURCE}")
    return value
