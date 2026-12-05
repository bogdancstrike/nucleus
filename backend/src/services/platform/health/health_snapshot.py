"""The full health snapshot an operator sees: every probe with its timing."""

from __future__ import annotations

import os
import platform
import socket
from typing import Any

from src.config import Config
from src.core.utils.clock import iso, now
from src.services.platform.health.probes import (
    _STARTED_AT,
    probe_cache,
    probe_database,
    uptime_seconds,
)


def probe_storage() -> dict[str, Any]:
    """Object storage, and *which* store is answering.

    The name matters as much as the status: the local-directory fallback works
    on a laptop and streams every byte through this process, which is a trade
    nobody should be making in a deployment without knowing it.
    """
    from src.core.files import storage

    # Named from the configuration rather than from the store object, so the
    # snapshot still says *which* store failed when building it is what failed.
    # It reported only "unavailable" before, which tells an operator that
    # something is wrong and nothing about where to look — and the local
    # fallback's directory being unwritable is exactly that case.
    configured = "object" if Config.STORAGE_ENDPOINT else "local"
    try:
        store = storage.for_config()
        return {"store": store.name, **store.health()}
    except Exception as exc:
        return {
            "store": configured,
            "status": "unavailable",
            "latency_ms": None,
            "error": str(exc)[:300],
        }


def probe_auth() -> dict[str, Any]:
    """Reaches Keycloak for the realm keys, so it is deliberately not part of
    readiness: the API serves cached-key traffic perfectly well while the
    identity provider restarts."""
    from src.core.auth import auth_health

    return auth_health()


def snapshot(*, include_auth: bool = True, include_process: bool = False) -> dict[str, Any]:
    """Everything §24 renders: each dependency, plus who is reporting it."""
    checks = {
        "database": probe_database(),
        "cache": probe_cache(),
        "storage": probe_storage(),
    }
    if include_auth:
        checks["identity"] = probe_auth()

    degraded = [name for name, state in checks.items() if state.get("status") == "unavailable"]
    critical = "database" in degraded
    body: dict[str, Any] = {
        "status": "unhealthy" if critical else "degraded" if degraded else "healthy",
        "degraded": degraded,
        "service": Config.SERVICE_NAME,
        "environment": Config.ENVIRONMENT,
        "version": Config.APP_VERSION,
        "started_at": iso(_STARTED_AT),
        "uptime_seconds": uptime_seconds(),
        "checked_at": iso(now()),
        "checks": checks,
    }
    if include_process:
        # Which machine, which worker, which runtime: for whoever operates the
        # platform, not for an anonymous poller fingerprinting it.
        body.update({"host": socket.gethostname(), "pid": os.getpid(), "python": platform.python_version()})
    return body
