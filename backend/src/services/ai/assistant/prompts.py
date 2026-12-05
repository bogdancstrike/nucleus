"""Saved prompts: text a person sends again, the most recently used first."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core.utils.clock import iso, now
from src.services.ai import usage as ai
from src.services.ai.assistant.library_fields import name_of, own, text_of


def prompt_dict(row) -> dict[str, Any]:
    return {
        "id": str(row.id),
        "title": row.title,
        "text": row.text,
        "created_at": iso(row.created_at),
        "used_at": iso(row.used_at),
    }


def _prompt(session, prompt_id: Any, principal):
    from src.models.assistant_library import AssistantPrompt

    return own(session, AssistantPrompt, prompt_id, principal, field="prompt_id", noun="saved prompt")


def list_prompts(session, *, principal) -> dict[str, Any]:
    """Used most recently first; never-used ones after, newest first."""
    from src.models.assistant_library import AssistantPrompt

    principal.require(ai.AI_PERMISSION)
    rows = session.scalars(
        select(AssistantPrompt).where(AssistantPrompt.user_id == principal.user_id)
        .order_by(AssistantPrompt.used_at.desc().nulls_last(), AssistantPrompt.created_at.desc())
    ).all()
    return {"items": [prompt_dict(row) for row in rows], "total": len(rows)}


def create_prompt(session, body: dict[str, Any] | None, *, principal) -> dict[str, Any]:
    from src.models.assistant_library import AssistantPrompt

    principal.require(ai.AI_PERMISSION)
    body = body or {}
    row = AssistantPrompt(user_id=principal.user_id, title=name_of(body.get("title"), "title"),
                          text=text_of(body.get("text"), "text", required=True), created_at=now())
    session.add(row)
    session.flush()
    return prompt_dict(row)


def update_prompt(session, prompt_id: Any, body: dict[str, Any] | None, *, principal) -> dict[str, Any]:
    principal.require(ai.AI_PERMISSION)
    row = _prompt(session, prompt_id, principal)
    body = body or {}
    if "title" in body:
        row.title = name_of(body.get("title"), "title")
    if "text" in body:
        row.text = text_of(body.get("text"), "text", required=True)
    session.flush()
    return prompt_dict(row)


def delete_prompt(session, prompt_id: Any, *, principal) -> dict[str, Any]:
    principal.require(ai.AI_PERMISSION)
    row = _prompt(session, prompt_id, principal)
    ident = str(row.id)
    session.delete(row)
    session.flush()
    return {"id": ident, "deleted": True}


def use_prompt(session, prompt_id: Any, *, principal) -> dict[str, Any]:
    """Stamp a prompt as just used, so it rises to the top of the list."""
    principal.require(ai.AI_PERMISSION)
    row = _prompt(session, prompt_id, principal)
    row.used_at = now()
    session.flush()
    return prompt_dict(row)
