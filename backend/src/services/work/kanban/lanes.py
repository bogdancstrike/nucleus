"""Lanes: create, change, remove (moving their cards), and reorder."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import ConflictError, ValidationError
from src.services.work.kanban.access import _board_row, _lane_row, _require_writable
from src.services.work.kanban.serializers import _lane
from src.services.work.kanban.vocabulary import MAX_LANES
from src.services.work.kanban import inputs


def create_lane(session, board_id: Any, payload: Any, *, principal) -> dict[str, Any]:
    """A column somebody named. The thing `/tasks` deliberately cannot do."""
    from src.models.work.kanban import BoardLane

    row = _board_row(session, board_id, principal)
    _require_writable(row, principal)
    body = payload if isinstance(payload, dict) else {}

    live = [lane for lane in row.lanes if lane.deleted_at is None]
    if len(live) >= MAX_LANES:
        raise ConflictError(
            f"A board holds at most {MAX_LANES} lanes.", details={"lanes": len(live)}
        )

    name = inputs.text(body, "name", limit=80)
    if not name:
        raise ValidationError("A lane needs a name.")

    is_done = inputs.flag(body, "is_done")
    if is_done:
        _clear_done(live)

    lane = BoardLane(
        board_id=row.id,
        name=name[:80],
        position=max((item.position for item in live), default=-1) + 1,
        wip_limit=_wip_limit(body.get("wip_limit")),
        is_done=is_done,
    )
    session.add(lane)
    session.flush()
    return _lane(lane)


def update_lane(session, lane_id: Any, payload: Any, *, principal) -> dict[str, Any]:
    row = _lane_row(session, lane_id, principal)
    board_row = _board_row(session, row.board_id, principal)
    _require_writable(board_row, principal)
    body = payload if isinstance(payload, dict) else {}

    if "name" in body:
        name = inputs.text(body, "name", limit=80)
        if not name:
            raise ValidationError("A lane needs a name.")
        row.name = name[:80]
    if "wip_limit" in body:
        row.wip_limit = _wip_limit(body.get("wip_limit"))
    if "is_done" in body:
        wanted = inputs.flag(body, "is_done")
        if wanted:
            # One "done" per board: two of them is two answers to "how much
            # have we shipped".
            _clear_done([lane for lane in board_row.lanes if lane.deleted_at is None])
        row.is_done = wanted
    session.flush()
    return _lane(row)


def _clear_done(lanes) -> None:
    for lane in lanes:
        lane.is_done = False


def _wip_limit(raw: Any) -> int | None:
    if raw in (None, ""):
        return None
    try:
        value = int(raw)
    except (TypeError, ValueError) as exc:
        raise ValidationError("wip_limit must be a whole number.") from exc
    if value < 1:
        # Zero would be a lane nothing may enter, which is not a limit.
        raise ValidationError("A work-in-progress limit is at least 1, or nothing at all.")
    return value
