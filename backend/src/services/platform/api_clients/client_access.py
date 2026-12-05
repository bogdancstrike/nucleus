"""Loading an API client, and the owner-or-administrator rule for changing it."""

from __future__ import annotations

from src.core.http.errors import ForbiddenError
from src.core.utils.pagination import parse_uuid
from src.core.data.repository import get_or_404


def _client(session, client_id: str):
    from src.models.platform import ApiClient

    row = get_or_404(
        session,
        ApiClient,
        parse_uuid(client_id, field="id"),
        "That API client does not exist.",
        live=True,
    )
    return row


def _managed_client(session, client_id: str, *, principal):
    """A client the caller may change: their own, or any when an administrator.

    A key acts as the client's *owner*, so rotating somebody else's client
    mints a working key that acts as them — `api.manage` alone must not reach
    that far. Reading stays open to every `api.manage` holder (no secret is
    ever shown twice); minting, editing, revoking and removing do not.
    """
    row = _client(session, client_id)
    _require_owner(row, principal)
    return row


def _require_owner(row, principal) -> None:
    if row.owner_id != principal.user_id and not principal.is_admin:
        raise ForbiddenError(
            "Only the client's owner or an administrator can change it.",
            details={"client_id": str(row.id)},
        )
