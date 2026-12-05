"""The health history: one series per service over a window."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from sqlalchemy import select

from src.core.utils.clock import iso, now
from src.services.platform.health.service_history import _moment, _service_history

#: The windows the page offers, and how far back each looks.
PERIODS: dict[str, int] = {
    "8h": 8,
    "1d": 24,
    "7d": 24 * 7,
    "30d": 24 * 30,
}


def history(session, args, *, principal) -> dict[str, Any]:
    """Every monitored service, and what it was doing across a window.

    Bucketed by an interval chosen from the window, so eight hours is drawn
    at its own resolution and thirty days is drawn at a readable one. A bucket
    takes the **worst** status in it and the **mean** latency: an outage that
    lasted twenty minutes inside an hourly bucket is an outage, and averaging
    statuses would round it away — which is precisely the reading somebody is
    on this page to avoid.
    """
    from src.models.platform import ServiceHealth

    principal.require("health.view")
    period, since, until = _window(args)

    rows = session.scalars(
        select(ServiceHealth).order_by(ServiceHealth.category, ServiceHealth.name)
    ).all()

    services = [_service_history(row, since, until) for row in rows]
    return {
        "period": period,
        "from": iso(since),
        "to": iso(until),
        "periods": sorted(PERIODS, key=lambda key: PERIODS[key]),
        "services": services,
        # Counted over the window rather than over "now", because the page's
        # own headline should agree with the charts underneath it.
        "counts": {
            "services": len(services),
            "healthy_now": sum(1 for row in rows if row.status == "HEALTHY"),
            "incidents": sum(len(service["incidents"]) for service in services),
        },
    }


def _window(args) -> tuple[str, Any, Any]:
    """The window asked for: a named period, or an explicit pair of moments.

    A custom range is two ISO moments. Anything unparseable falls back to the
    default period rather than being refused: a health page that answers a
    malformed query with a 400 is a health page somebody cannot use during the
    incident it exists for.
    """
    args = args or {}
    until = now()
    raw_from = str(args.get("from") or "").strip()
    raw_to = str(args.get("to") or "").strip()

    if raw_from:
        started = _moment(raw_from)
        ended = _moment(raw_to) or until
        if started and ended > started:
            return "custom", started, ended

    period = str(args.get("period") or "1d").strip()
    hours = PERIODS.get(period)
    if hours is None:
        period, hours = "1d", PERIODS["1d"]
    return period, until - timedelta(hours=hours), until
