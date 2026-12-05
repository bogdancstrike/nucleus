"""Rotating, revoking and removing credentials and clients."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.core import audit
from src.core.utils.clock import iso, now
from src.core.http.errors import ConflictError
from src.core.utils.pagination import parse_uuid
from src.core.data.repository import get_or_404
from src.services.platform.api_clients.credentials import PERMISSION
from src.services.platform.api_clients.client_secrets import credential_state, summarise_credential
from src.services.platform.api_clients.client_access import _managed_client, _require_owner


def revoke(session, credential_id: str, *, principal) -> dict[str, Any]:
    """Kill a credential now, and keep the row.

    Revocation is what somebody does when a key has leaked, and the question
    afterwards is always *when, and by whom* — a row that vanished answers
    neither. Refused a second time rather than silently accepted, because
    "revoke" twice suggests the first one did not take.
    """
    principal.require(PERMISSION)
    from src.models.platform import ApiCredential

    row = get_or_404(
        session,
        ApiCredential,
        parse_uuid(credential_id, field="id"),
        "That credential does not exist.",
    )
    from src.models.platform import ApiClient

    owner = session.get(ApiClient, row.api_client_id)
    if owner is not None:
        _require_owner(owner, principal)
    if row.revoked_at is not None:
        raise ConflictError(
            f"{row.prefix}… was already revoked {iso(row.revoked_at)[:10]}.",
            details={"revoked_at": iso(row.revoked_at)},
        )

    moment = now()
    row.revoked_at = moment
    row.revoked_by_id = principal.user_id
    row.status = "REVOKED"

    audit.record(
        session,
        action="DELETE",
        resource_type="api_credential",
        resource_id=row.id,
        resource_label=f"{row.prefix}…",
        principal=principal,
        before={"state": "ACTIVE"},
        after={"state": "REVOKED"},
        message=f"revoked {row.prefix}…",
    )
    session.flush()
    return summarise_credential(row)


def remove(session, client_id: str, *, principal) -> dict[str, Any]:
    """Retire a client, revoking every credential it holds.

    The revocation is the point. A soft-deleted client whose credentials stayed
    live would be a consumer nothing lists any more, still able to call — which
    is the worst of both, and exactly the shape of bug a retired *group* had.
    """
    principal.require(PERMISSION)
    from src.models.platform import ApiCredential

    row = _managed_client(session, client_id, principal=principal)
    moment = now()
    live = [
        item
        for item in session.scalars(
            select(ApiCredential).where(ApiCredential.api_client_id == row.id)
        ).all()
        if credential_state(item) == "ACTIVE"
    ]
    for item in live:
        item.revoked_at = moment
        item.revoked_by_id = principal.user_id
        item.status = "REVOKED"

    label = row.name
    row.deleted_at = moment
    row.status = "REVOKED"

    audit.record(
        session,
        action="DELETE",
        resource_type="api_client",
        resource_id=row.id,
        resource_label=label,
        principal=principal,
        before={"live_credentials": len(live)},
        message=f"retired {label}, revoking {len(live)} live "
        + ("credential" if len(live) == 1 else "credentials"),
    )
    session.flush()
    return {
        "deleted": True,
        "id": str(row.id),
        "name": label,
        "credentials_revoked": len(live),
    }
