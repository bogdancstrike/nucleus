"""One API client in full: credentials, scopes, usage and recent calls."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core.utils.clock import iso
from src.services.platform.api_clients.credentials import MAX_REQUESTS, PERMISSION
from src.services.platform.api_clients.client_secrets import summarise_credential
from src.services.platform.api_clients.client_access import _client
from src.services.platform.api_clients.reads import _counts, summarise


def entry(session, client_id: str, *, principal) -> dict[str, Any]:
    """One client: its credentials, and the requests it has recently made."""
    principal.require(PERMISSION)
    from src.models.platform import ApiCredential, ApiRequestLog

    row = _client(session, client_id)
    credentials = session.scalars(
        select(ApiCredential)
        .where(ApiCredential.api_client_id == row.id)
        .order_by(ApiCredential.created_at.desc())
    ).all()
    requests = session.scalars(
        select(ApiRequestLog)
        .where(ApiRequestLog.api_client_id == row.id)
        .order_by(ApiRequestLog.requested_at.desc())
        .limit(MAX_REQUESTS)
    ).all()

    counted, live = _counts(session, [row.id])
    return {
        **summarise(row, credentials=counted.get(row.id, 0), live=live.get(row.id, 0)),
        "credentials": [summarise_credential(item) for item in credentials],
        "recent_requests": [
            {
                "id": str(item.id),
                "requested_at": iso(item.requested_at),
                "method": item.method,
                "path": item.path,
                "status_code": item.status_code,
                "duration_ms": float(item.duration_ms or 0),
                "ip_address": item.ip_address,
                "bytes_out": int(item.bytes_out or 0),
            }
            for item in requests
        ],
        # Said explicitly, because the number beside it is a *lifetime* total
        # and these are a window. Two questions, and a screen that put them
        # together unlabelled would read as one answer.
        "recent_window": len(requests),
        "recent_failures": sum(1 for item in requests if item.status_code >= 400),
    }
