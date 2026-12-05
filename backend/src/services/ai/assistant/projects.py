"""Projects: a person's sets of conversations, each with instructions of its own."""

from __future__ import annotations

from typing import Any

from sqlalchemy import func, select, update

from src.core.utils.clock import iso, now
from src.services.ai import usage as ai
from src.services.ai.assistant.library_fields import name_of, own, text_of


def project_dict(row, conversations: int = 0) -> dict[str, Any]:
    return {
        "id": str(row.id),
        "name": row.name,
        "instructions": row.instructions or "",
        "conversation_count": int(conversations),
        "created_at": iso(row.created_at),
        "updated_at": iso(row.updated_at),
    }


def _counts(session, ids: list) -> dict[Any, int]:
    from src.models.assistant import AssistantConversation

    if not ids:
        return {}
    rows = session.execute(
        select(AssistantConversation.project_id, func.count())
        .where(AssistantConversation.project_id.in_(ids))
        .group_by(AssistantConversation.project_id)
    ).all()
    return {project_id: int(count) for project_id, count in rows}


def _project(session, project_id: Any, principal):
    from src.models.assistant_library import AssistantProject

    return own(session, AssistantProject, project_id, principal, field="project_id", noun="project")


def list_projects(session, *, principal) -> dict[str, Any]:
    from src.models.assistant_library import AssistantProject

    principal.require(ai.AI_PERMISSION)
    rows = session.scalars(
        select(AssistantProject).where(AssistantProject.user_id == principal.user_id)
        .order_by(AssistantProject.updated_at.desc(), AssistantProject.name)
    ).all()
    counts = _counts(session, [row.id for row in rows])
    return {"items": [project_dict(row, counts.get(row.id, 0)) for row in rows], "total": len(rows)}


def get_project(session, project_id: Any, *, principal) -> dict[str, Any]:
    principal.require(ai.AI_PERMISSION)
    row = _project(session, project_id, principal)
    return project_dict(row, _counts(session, [row.id]).get(row.id, 0))


def create_project(session, body: dict[str, Any] | None, *, principal) -> dict[str, Any]:
    from src.models.assistant_library import AssistantProject

    principal.require(ai.AI_PERMISSION)
    body = body or {}
    row = AssistantProject(user_id=principal.user_id, name=name_of(body.get("name"), "name"),
                           instructions=text_of(body.get("instructions", ""), "instructions", required=False))
    session.add(row)
    session.flush()
    return project_dict(row)


def update_project(session, project_id: Any, body: dict[str, Any] | None, *, principal) -> dict[str, Any]:
    principal.require(ai.AI_PERMISSION)
    row = _project(session, project_id, principal)
    body = body or {}
    if "name" in body:
        row.name = name_of(body.get("name"), "name")
    if "instructions" in body:
        row.instructions = text_of(body.get("instructions") or "", "instructions", required=False)
    row.updated_at = now()
    session.flush()
    return project_dict(row, _counts(session, [row.id]).get(row.id, 0))


def delete_project(session, project_id: Any, *, principal) -> dict[str, Any]:
    """Delete a project; its conversations stay, unfiled."""
    from src.models.assistant import AssistantConversation

    principal.require(ai.AI_PERMISSION)
    row = _project(session, project_id, principal)
    unfiled = session.execute(
        update(AssistantConversation).where(AssistantConversation.project_id == row.id).values(project_id=None)
    ).rowcount
    ident = str(row.id)
    session.delete(row)
    session.flush()
    return {"id": ident, "deleted": True, "unassigned": int(unfiled or 0)}


def instructions_for(session, project_id: Any) -> str:
    """A conversation's project instructions, or nothing."""
    from src.models.assistant_library import AssistantProject

    row = session.get(AssistantProject, project_id) if project_id else None
    return (row.instructions or "").strip() if row is not None else ""
