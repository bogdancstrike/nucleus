"""Liveness, readiness and the dependency probes."""

from __future__ import annotations

import time
from typing import Any

from src.config import Config
from src.core.utils.clock import iso, now

#: Wall-clock at import, which is process start for every practical purpose.
_STARTED_AT = now()


_STARTED_MONOTONIC = time.monotonic()


def uptime_seconds() -> float:
    return round(time.monotonic() - _STARTED_MONOTONIC, 3)


def liveness() -> dict[str, Any]:
    return {
        "status": "healthy",
        "service": Config.SERVICE_NAME,
        "environment": Config.ENVIRONMENT,
        "started_at": iso(_STARTED_AT),
        "uptime_seconds": uptime_seconds(),
        "checked_at": iso(now()),
    }


def probe_database() -> dict[str, Any]:
    """`SELECT 1` plus the pool's own accounting.

    The pool numbers are the useful half: a database that answers in 2ms while
    every connection is checked out is a database about to look very slow.
    """
    from sqlalchemy import text

    from src.core.data.db import get_engine

    started = time.perf_counter()
    try:
        engine = get_engine()
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        latency = round((time.perf_counter() - started) * 1000, 2)
        pool = engine.pool
        detail: dict[str, Any] = {"status": "healthy", "latency_ms": latency}
        # Not every pool implementation carries these (NullPool in tests).
        for name in ("size", "checkedin", "checkedout", "overflow"):
            probe = getattr(pool, name, None)
            if callable(probe):
                try:
                    detail[f"pool_{name}"] = probe()
                except Exception:  # pragma: no cover - diagnostics only
                    pass
        return detail
    except Exception as exc:
        return {
            "status": "unavailable",
            "latency_ms": round((time.perf_counter() - started) * 1000, 2),
            "error": str(exc)[:300],
        }


def probe_cache() -> dict[str, Any]:
    from src.core.data import cache

    return cache.health()


def readiness() -> tuple[dict[str, Any], bool]:
    """The report, and whether the process should accept traffic."""
    database = probe_database()
    cache_state = probe_cache()
    ready = database["status"] == "healthy"
    return (
        {
            "status": "ready" if ready else "not_ready",
            "service": Config.SERVICE_NAME,
            "environment": Config.ENVIRONMENT,
            "uptime_seconds": uptime_seconds(),
            "checked_at": iso(now()),
            "checks": {
                "database": database,
                # Reported so a degraded cache is visible, but never fatal.
                "cache": cache_state,
            },
        },
        ready,
    )
