"""Meeting notes on calendar events, and the tasks taken from them."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import select

from src.core.utils.clock import iso
from src.core.utils.pagination import parse_uuid
from src.core.data.repository import get_or_404
from src.services.collaboration.docs.blocks import EDIT, MEETINGS_SPACE, VIEW
from src.services.collaboration.docs.page_templates import meeting_blocks
from src.services.collaboration.docs.page_view import _person, page
from src.services.collaboration.docs.page_writes import create_page


def meetings_space(session, principal=None):
    """The space meeting notes are filed in, made the first time it is needed."""
    from src.models.collaboration.wiki import DocSpace

    row = session.scalars(
        select(DocSpace).where(DocSpace.kind == "MEETINGS", DocSpace.deleted_at.is_(None))
        .order_by(DocSpace.created_at).limit(1)
    ).first()
    if row is None:
        row = DocSpace(key=MEETINGS_SPACE, name="Meetings", icon="🗓️", color="#0E9F6E", kind="MEETINGS",
                       description="Notes from meetings, filed by the calendar event they were taken in.",
                       position=-1024, created_by_id=getattr(principal, "user_id", None))
        session.add(row)
        session.flush()
    return row


def meeting_notes(session, args, *, principal) -> dict[str, Any]:
    """The notes taken in one event."""
    from src.models.collaboration.wiki import DocPage

    principal.require(VIEW)
    event_id = parse_uuid(args.get("event_id"), field="event_id")
    rows = session.scalars(
        select(DocPage).where(DocPage.event_id == event_id, DocPage.deleted_at.is_(None))
        .order_by(DocPage.created_at)
    ).all()
    items = []
    for row in rows:
        actions = [block for block in row.blocks or [] if block.get("kind") == "action" and block.get("text")]
        items.append({
            "id": str(row.id), "title": row.title, "updated_at": iso(row.updated_at),
            "created_by": _person(row.created_by),
            "actions": len(actions), "tasks": sum(1 for block in actions if block.get("task_id")),
        })
    return {"items": items, "can_edit": principal.can(EDIT)}


def take_notes(session, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Open the event's notes — the existing page, or a new one filled in."""
    from src.models.business import CalendarEvent
    from src.models.collaboration.wiki import DocPage

    principal.require(EDIT)
    principal.require("calendar.view")
    event_id = parse_uuid((payload or {}).get("event_id"), field="event_id")
    event = get_or_404(session, CalendarEvent, event_id, "That event does not exist.", live=True)
    existing = session.scalars(
        select(DocPage).where(DocPage.event_id == event.id, DocPage.deleted_at.is_(None))
        .order_by(DocPage.created_at).limit(1)
    ).first()
    if existing is not None and not (payload or {}).get("new"):
        return {**page(session, existing.id, principal=principal), "created": False}
    space = meetings_space(session, principal)
    day = event.starts_at.strftime("%Y-%m-%d") if isinstance(event.starts_at, datetime) else ""
    result = create_page(session, {
        "space_id": str(space.id), "title": f"{event.title} — {day}".strip(" —"), "icon": "🗓️",
        "template": "meeting", "blocks": meeting_blocks(event),
    }, principal=principal, event_id=event.id)
    return {**result, "created": True}
