"""Cleaning what a conversation is sent with: its mode, its knowledge sources and its title."""

from __future__ import annotations

from typing import Any

from src.core.utils.cleaners import string_of
from src.core.utils.value_cleaners import flag_of
from src.core.http.errors import ValidationError
from src.core.utils.pagination import parse_uuid
from src.services.ai.assistant.serializers import MODES


def _mode(raw: Any, default: str = "general") -> str:
    mode = str(raw or default).strip().lower()
    if mode not in MODES:
        raise ValidationError("mode must be general or data", details={"field": "mode", "allowed": list(MODES)})
    return mode


def _sources(session, raw: Any, *, principal) -> dict[str, Any]:
    """What a Data-mode turn may read, checked against what the reader may see."""
    from src.services.knowledge import collections as knowledge

    if not isinstance(raw, dict):
        raise ValidationError("sources must be an object.", details={"field": "sources"})
    visible = {str(i) for i in knowledge.visible_ids(session, principal)}
    collections = [_identifier(c, "collections") for c in _listed(raw.get("collections"), "collections")][:20]
    hidden = [c for c in collections if c not in visible]
    if hidden:
        raise ValidationError("You may not use those collections.", details={"collections": hidden})
    documents = [_identifier(d, "documents") for d in _listed(raw.get("documents"), "documents")][:100]
    records = flag_of(raw.get("records"), field="records", default=True)
    if not records and not collections:
        raise ValidationError("Choose your records, a collection, or both.", details={"field": "sources"})
    return {"records": records, "collections": collections, "documents": documents}


def _listed(raw: Any, field: str) -> list:
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise ValidationError(f"{field} must be a list.", details={"field": field})
    return raw


def _identifier(raw: Any, field: str) -> str:
    from src.core.utils.pagination import parse_uuid

    if not isinstance(raw, str):
        raise ValidationError(f"{field} must hold ids.", details={"field": field})
    return str(parse_uuid(raw, field=field))


def _title(raw: Any) -> str:
    title = " ".join(string_of(raw, field="title").split())[:200]
    if not title:
        raise ValidationError("A conversation needs a title.", details={"field": "title"})
    return title
