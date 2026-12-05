"""Applying an approved change to its record, and describing it in the inbox."""

from __future__ import annotations

from typing import Any

from src.models.decisions.approvals import ApprovalRequest
from src.services.records import writes as record_writes


def _apply_change(session, row: ApprovalRequest, *, approved: bool, principal, comment: str) -> None:
    if not approved:
        return
    from src.services.records.explorer import resource_for

    payload = row.payload or {}
    resource = resource_for(payload.get("resource_type"))
    record = record_writes._load(session, resource, payload.get("record_id"))
    values = record_writes._coerced(session, resource, dict(payload.get("values") or {}),
                                    creating=False)
    record_writes.apply_values(session, resource, record, values, principal=principal)


def _describe_change(session, row: ApprovalRequest) -> dict[str, Any]:
    payload = row.payload or {}
    before = payload.get("before") or {}
    return {
        "changes": [
            {"field": name, "before": before.get(name), "after": value}
            for name, value in (payload.get("values") or {}).items()
        ]
    }
