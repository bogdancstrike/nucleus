"""Seeding the service-health history."""

from __future__ import annotations

from datetime import timedelta
from typing import Any


def _health_series(rng, anchor) -> list[dict[str, Any]]:
    """One service's month, coarse at the far end and hourly at the near one.

    Incidents come in *runs* rather than as independent draws, because that is
    what an outage is: a service that flickers unhealthy for one isolated hour
    every day is a pattern no real dependency has, and a page drawn from it
    teaches somebody to read noise.
    """
    points: list[dict[str, Any]] = []
    # Four-hourly from 30 days back to 2 days back, then hourly to now.
    steps = [(hours, 4) for hours in range(30 * 24, 48, -4)]
    steps += [(hours, 1) for hours in range(48, -1, -1)]

    # How many more points the current incident has left to run.
    remaining = 0
    status = "HEALTHY"
    for hours, _width in steps:
        if remaining > 0:
            remaining -= 1
        elif rng.chance(0.04):
            status = rng.weighted((("DEGRADED", 0.75), ("UNAVAILABLE", 0.25)))
            remaining = rng.integer(1, 5)
        else:
            status = "HEALTHY"
        points.append({
            "at": (anchor - timedelta(hours=hours)).isoformat(),
            # A degraded service is slow, which is usually how it is noticed.
            "latency_ms": float(
                rng.decimal(0.5, 60) if status == "HEALTHY" else rng.decimal(120, 900)
            ),
            "status": status,
        })
    return points
