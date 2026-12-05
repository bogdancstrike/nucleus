"""Recording what an API key was used for, per request."""

from __future__ import annotations

from typing import Any

from src.core.clock import now
from src.core.db import session_scope
from src.models.platform import ApiClient, ApiRequestLog


def _caller_address() -> str:
    from src.core.auth.fingerprint import client_address

    return client_address()


def capture(status_code: int) -> dict[str, Any] | None:
    """What one keyed request should leave in `api_request_logs`, or None."""
    from time import perf_counter

    from flask import g, request

    client_id = getattr(g, "api_client_id", None)
    if client_id is None:
        return None
    started = getattr(g, "request_started", None)
    return {
        "api_client_id": client_id,
        "requested_at": now(),
        "method": request.method[:8],
        "path": str(request.url_rule or request.path)[:300],
        "status_code": int(status_code),
        "duration_ms": round((perf_counter() - started) * 1000, 2) if started else 0,
        "ip_address": (_caller_address() or "")[:64] or None,
        "bytes_out": 0,
    }


def record_usage(row: dict[str, Any] | None) -> None:
    """Write the usage row and bump the client's counters; never raises."""
    if not row:
        return
    try:
        from src.core.db import session_scope
        from src.models.platform import ApiClient, ApiRequestLog

        with session_scope() as session:
            session.add(ApiRequestLog(**row))
            client = session.get(ApiClient, row["api_client_id"])
            if client is not None:
                client.requests_total = int(client.requests_total or 0) + 1
                client.requests_today = int(client.requests_today or 0) + 1
                client.last_used_at = row["requested_at"]
    except Exception:  # noqa: BLE001 - a usage count is never worth a 500
        pass
