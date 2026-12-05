"""Cleaning what projects and saved prompts are sent with, and finding the caller's own."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import NotFoundError, ValidationError
from src.core.utils.cleaners import string_of
from src.core.utils.pagination import parse_uuid
from src.models.assistant_library import MAX_NAME, MAX_TEXT


def name_of(raw: Any, field: str) -> str:
    """A one-line name: spaces collapsed, required, at most 80 characters."""
    name = " ".join(string_of(raw, field=field).split())
    if not name:
        raise ValidationError(f"A {field} is required.", details={"field": field})
    if len(name) > MAX_NAME:
        raise ValidationError(f"Keep the {field} to {MAX_NAME} characters.", details={"field": field})
    return name


def text_of(raw: Any, field: str, *, required: bool) -> str:
    """Free text, trimmed, at most 4000 characters."""
    text = string_of(raw, field=field).strip()
    if required and not text:
        raise ValidationError(f"Write the {field} first.", details={"field": field})
    if len(text) > MAX_TEXT:
        raise ValidationError(f"Keep the {field} to {MAX_TEXT} characters.", details={"field": field})
    return text


def own(session, model, raw_id: Any, principal, *, field: str, noun: str):
    """The caller's row, or the same 404 for "not yours" as for "not there"."""
    identifier = parse_uuid(raw_id, field=field)
    row = session.get(model, identifier)
    if row is None or row.user_id != principal.user_id:
        raise NotFoundError(f"That {noun} does not exist.", details={"id": str(identifier)})
    return row


def project_id_of(session, raw: Any, principal) -> Any:
    """A conversation's `project_id`: one of the caller's projects, or None to unfile it."""
    from src.models.assistant_library import AssistantProject

    if raw in (None, ""):
        return None
    return own(session, AssistantProject, raw, principal, field="project_id", noun="project").id
