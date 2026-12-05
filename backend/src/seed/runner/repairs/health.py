"""Repairing the service-health history when it has gone stale."""

from __future__ import annotations

from datetime import timedelta

from sqlalchemy import select

from src.core.utils.clock import now
from src.seed.support import Rng


def sync_health(session) -> dict[str, int]:
    """Give every monitored service a month of history to draw.

    The seventh repair, and an *edit* like `sync_org` — safe for the same
    reason: a health history is a recording, not a decision anybody made.

    The column was seeded with twenty-four hourly points, which is exactly one
    day, so `/admin/health`'s 7d and 30d windows drew empty charts on any
    database seeded before the page could ask for them. Rewritten rather than
    appended to, because a series stitched from two generators has a visible
    seam at the join and somebody would read it as an incident.
    """
    from src.models.platform import ServiceHealth
    from src.seed.operations import _health_series

    # Anchored on *now* rather than on the original seed's moment: a history
    # that ends a fortnight ago draws a chart with nothing in the window
    # anybody actually looks at.
    anchor = now()
    rng = Rng(int(anchor.timestamp() * 1000), anchor)
    rows = session.scalars(select(ServiceHealth)).all()
    extended = 0
    points = 0
    for row in rows:
        if len(row.history or []) >= 200 and not _history_is_stale(row.history, anchor):
            continue
        series = _health_series(rng.derive(f"health:{row.key}"), anchor)
        row.history = series
        extended += 1
        points = len(series)
    return {"extended": extended, "points": points}


#: How old the newest health reading may be before the history counts as stale.
HEALTH_STALE_AFTER = timedelta(days=1)


def _history_is_stale(history, anchor) -> bool:
    """Whether a history ends so long ago that the windows on screen are empty.

    A month of points is not enough on its own: a database seeded in September
    and opened in November has two hundred readings, all of them outside the
    8h, 1d and 7d windows — so `sync_health` used to call it "already has a
    month of history" and leave every chart on `/admin/health` blank.
    """
    from src.core.utils.clock import parse

    readings = [parse(str(point.get("at") or "")) for point in history if isinstance(point, dict)]
    newest = max((at for at in readings if at is not None), default=None)
    return newest is None or anchor - newest > HEALTH_STALE_AFTER
