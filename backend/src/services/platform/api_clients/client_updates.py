"""Editing an API client: name, scopes, limits and allow-list, with a readable change sentence."""

from __future__ import annotations

from typing import Any

from src.core import audit, vocabulary
from src.core.http.errors import ValidationError
from src.services.platform.api_clients.credentials import (
    _NAME,
    PERMISSION,
    _checked,
    _checked_scopes,
)
from src.services.platform.api_clients.reads import _counts, summarise
from src.services.platform.api_clients.client_access import _managed_client
from src.services.platform.api_clients.changes import _bounded
from src.core.utils.cleaners import string_of


def update(session, client_id: str, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Edit a client: its name, its scopes, its limits, its addresses."""
    principal.require(PERMISSION)
    row = _managed_client(session, client_id, principal=principal)

    before = {"name": row.name, "scopes": sorted(row.scopes or []), "status": row.status}
    if "name" in payload:
        row.name = _checked(payload.get("name"), _NAME, "client name")
    if "description" in payload:
        row.description = string_of(payload.get("description"), field="description").strip() or None
    if "scopes" in payload:
        row.scopes = _checked_scopes(payload.get("scopes"), principal=principal)
    if "status" in payload:
        wanted = string_of(payload.get("status"), field="status").strip().upper()
        if wanted not in vocabulary.API_CLIENT_STATUS:
            raise ValidationError(
                f"{wanted!r} is not a client status.",
                details={"allowed": list(vocabulary.API_CLIENT_STATUS)},
            )
        row.status = wanted
    if "rate_limit_per_minute" in payload:
        row.rate_limit_per_minute = _bounded(
            payload.get("rate_limit_per_minute"), row.rate_limit_per_minute, 1, 100_000
        )
    if "quota_per_day" in payload:
        row.quota_per_day = _bounded(
            payload.get("quota_per_day"), row.quota_per_day, 1, 100_000_000
        )
    if "allowed_ips" in payload:
        # A JSON null is "no address", not the address "None".
        row.allowed_ips = [
            str(item).strip() for item in (payload.get("allowed_ips") or [])
            if item is not None and str(item).strip()
        ]

    after = {"name": row.name, "scopes": sorted(row.scopes or []), "status": row.status}
    audit.record(
        session,
        action="UPDATE",
        resource_type="api_client",
        resource_id=row.id,
        resource_label=row.name,
        principal=principal,
        before=before,
        after=after,
        message=_change_sentence(row.name, before, after),
    )
    session.flush()
    counted, live = _counts(session, [row.id])
    return summarise(row, credentials=counted.get(row.id, 0), live=live.get(row.id, 0))


def _change_sentence(name: str, before: dict[str, Any], after: dict[str, Any]) -> str:
    """What moved, in words.

    "updated an API client" is the audit message nobody can act on; a scope
    that was added is the thing a security review is looking for.
    """
    added = sorted(set(after["scopes"]) - set(before["scopes"]))
    removed = sorted(set(before["scopes"]) - set(after["scopes"]))
    parts = []
    if added:
        parts.append(f"+{', '.join(added)}")
    if removed:
        parts.append(f"-{', '.join(removed)}")
    if before["status"] != after["status"]:
        parts.append(f"{before['status'].lower()} → {after['status'].lower()}")
    return f"edited {name}" + (f" ({'; '.join(parts)})" if parts else "")
