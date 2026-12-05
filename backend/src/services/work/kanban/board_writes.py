"""Creating, changing and removing boards."""

from __future__ import annotations

from typing import Any

from src.core import sharing
from src.core.utils.clock import now
from src.core.http.errors import ValidationError
from src.services.work.kanban.access import _board_row
from src.services.work.kanban.serializers import _board
from src.services.work.kanban.vocabulary import (
    MANAGE_PERMISSION,
    RESOURCE,
    SHARE_PERMISSION,
    STARTER_LANES,
)
from src.services.work.kanban import inputs
from src.services.work.kanban.board_keys import _board_key


def create_board(session, payload: Any, *, principal) -> dict[str, Any]:
    principal.require(MANAGE_PERMISSION)
    from src.core import audit
    from src.models.work.kanban import Board, BoardLane

    body = payload if isinstance(payload, dict) else {}
    name = inputs.text(body, "name", limit=160)
    if not name:
        raise ValidationError("A board needs a name.")

    scope = sharing.scope_of(
        body.get("scope"), principal=principal, share_permission=SHARE_PERMISSION
    )
    row = Board(
        key=_board_key(session, inputs.text(body, "key", limit=40), name),
        name=name[:160],
        description=inputs.text(body, "description", limit=inputs.DESCRIPTION_LIMIT) or None,
        owner_id=principal.user_id,
        organization_id=principal.organization_id,
        scope=scope,
    )
    session.add(row)
    session.flush()

    # Started with lanes: a board created empty is a board whose first action
    # is administration rather than work.
    for position, (lane_name, is_done) in enumerate(STARTER_LANES):
        session.add(
            BoardLane(board_id=row.id, name=lane_name, position=position, is_done=is_done)
        )
    session.flush()

    sharing.replace_members(
        session,
        RESOURCE,
        row.id,
        sharing.requested_members(body),
        principal=principal,
        owner_id=principal.user_id,
    )
    audit.record(
        session,
        action="CREATE",
        resource_type="kanban_board",
        resource_id=row.id,
        resource_label=row.name,
        principal=principal,
        after={"name": row.name, "key": row.key, "scope": row.scope},
    )
    session.refresh(row)
    return _board(row, principal, cards=0)


def update_board(session, board_id: Any, payload: Any, *, principal) -> dict[str, Any]:
    from src.core import audit

    row = _board_row(session, board_id, principal)
    sharing.require_owner(row, principal, kind="board")
    body = payload if isinstance(payload, dict) else {}
    before = {"name": row.name, "scope": row.scope, "is_archived": row.is_archived}

    if "name" in body:
        name = inputs.text(body, "name", limit=160)
        if not name:
            raise ValidationError("A board needs a name.")
        row.name = name[:160]
    if "description" in body:
        row.description = inputs.text(body, "description", limit=inputs.DESCRIPTION_LIMIT) or None
    if "is_archived" in body:
        row.is_archived = inputs.flag(body, "is_archived")
    if "scope" in body:
        row.scope = sharing.scope_of(
            body.get("scope"),
            current=row.scope,
            principal=principal,
            share_permission=SHARE_PERMISSION,
        )
    if "member_ids" in body:
        sharing.replace_members(
            session,
            RESOURCE,
            row.id,
            sharing.requested_members(body),
            principal=principal,
            owner_id=principal.user_id,
        )
    session.flush()
    audit.record(
        session,
        action="UPDATE",
        resource_type="kanban_board",
        resource_id=row.id,
        resource_label=row.name,
        principal=principal,
        before=before,
        after={"name": row.name, "scope": row.scope, "is_archived": row.is_archived},
    )
    return _board(row, principal)


def remove_board(session, board_id: Any, *, principal) -> dict[str, Any]:
    from src.core import audit

    row = _board_row(session, board_id, principal)
    sharing.require_owner(row, principal, kind="board")
    row.deleted_at = now()
    session.flush()
    audit.record(
        session,
        action="DELETE",
        resource_type="kanban_board",
        resource_id=row.id,
        resource_label=row.name,
        principal=principal,
    )
    return {"id": str(row.id), "name": row.name, "deleted": True}
