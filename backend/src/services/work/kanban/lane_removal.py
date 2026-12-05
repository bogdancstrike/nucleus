"""Removing a lane, and reordering the lanes of a board."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core.utils.clock import now
from src.core.http.errors import ConflictError, ValidationError
from src.services.work.kanban.access import _board_row, _lane_row, _require_writable
from src.services.work.kanban.fields import _next_position
from src.services.work.kanban.serializers import _lane


def remove_lane(session, lane_id: Any, args: Any, *, principal) -> dict[str, Any]:
    """Delete a lane, having moved its cards somewhere they can be found.

    Never a cascade. Losing somebody's work to a column they were tidying up
    is the single worst thing a board can do, so the destination is either
    named by the caller or is the lane to the left.

    Taken from the query string rather than a body: a `DELETE` with a body is
    carried unevenly by proxies and by every HTTP client in the stack — and
    `?move_to=` is a destination somebody can read in a log line.
    """
    from src.models.work.kanban import BoardCard

    row = _lane_row(session, lane_id, principal)
    board_row = _board_row(session, row.board_id, principal)
    _require_writable(board_row, principal)

    live = [lane for lane in board_row.lanes if lane.deleted_at is None and lane.id != row.id]
    if not live:
        raise ConflictError(
            "A board keeps at least one lane; its cards would have nowhere to go.",
            details={"lane": str(row.id)},
        )

    requested = str((args or {}).get("move_to") or "").strip()
    if requested:
        destination = next((lane for lane in live if str(lane.id) == requested), None)
        if destination is None:
            raise ValidationError(
                "That lane is not on this board.", details={"move_to": requested}
            )
    else:
        # The lane to the left, or the first one — wherever a reader would
        # look for the work next.
        earlier = [lane for lane in live if lane.position < row.position]
        destination = max(earlier, key=lambda lane: lane.position) if earlier else live[0]

    moved = session.scalars(
        select(BoardCard).where(BoardCard.lane_id == row.id, BoardCard.deleted_at.is_(None))
    ).all()
    tail = _next_position(session, destination.id)
    for offset, card_row in enumerate(moved):
        card_row.lane_id = destination.id
        card_row.position = tail + offset

    row.deleted_at = now()
    session.flush()
    return {
        "id": str(row.id),
        "deleted": True,
        "moved": len(moved),
        "moved_to": {"id": str(destination.id), "name": destination.name},
    }


def arrange_lanes(session, board_id: Any, payload: Any, *, principal) -> dict[str, Any]:
    """The whole column order at once, not one swap at a time.

    Sent whole because a drag produces one new order, and applying it as a
    series of swaps is a series of states a concurrent reader can observe —
    including ones where two lanes share a position.
    """
    row = _board_row(session, board_id, principal)
    _require_writable(row, principal)

    body = payload if isinstance(payload, dict) else {}
    order = body.get("lane_ids")
    if not isinstance(order, list) or not order:
        raise ValidationError("lane_ids must be the board's lanes in their new order.")

    live = {str(lane.id): lane for lane in row.lanes if lane.deleted_at is None}
    wanted = [str(item) for item in order]
    if set(wanted) != set(live):
        raise ValidationError(
            "lane_ids must name every lane on the board exactly once.",
            details={"expected": sorted(live), "received": wanted},
        )

    for position, lane_id in enumerate(wanted):
        live[lane_id].position = position
    session.flush()
    return {"lanes": [_lane(live[lane_id]) for lane_id in wanted]}
