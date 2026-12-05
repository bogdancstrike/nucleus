"""Removing a card from a board."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core.utils.clock import now
from src.services.work.kanban.access import _board_row, _card_row, _require_writable
from src.services.work.kanban.moves import _renumber


def remove_card(session, card_id: Any, *, principal) -> dict[str, Any]:
    """Delete a card, and re-parent whatever hung off it.

    Its children are not deleted with it: a story removed by mistake must not
    take three tasks' comments and history with it.
    """
    from src.core import audit
    from src.models.work.kanban import BoardCard

    row = _card_row(session, card_id, principal)
    board_row = _board_row(session, row.board_id, principal)
    _require_writable(board_row, principal)

    orphaned = session.scalars(
        select(BoardCard).where(BoardCard.parent_id == row.id, BoardCard.deleted_at.is_(None))
    ).all()
    for child in orphaned:
        child.parent_id = row.parent_id if row.parent_id else None

    row.deleted_at = now()
    if row.lane_id:
        _renumber(session, row.lane_id)
    session.flush()
    audit.record(
        session,
        action="DELETE",
        resource_type="kanban_card",
        resource_id=row.id,
        resource_label=f"{row.reference} {row.title}",
        principal=principal,
        metadata={"reparented": len(orphaned)},
    )
    return {
        "id": str(row.id),
        "reference": row.reference,
        "deleted": True,
        "reparented": len(orphaned),
    }
