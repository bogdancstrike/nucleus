"""Signing a session out, or every session but this one."""

from __future__ import annotations

from typing import Any

from src.core import audit
from src.core.utils.clock import now
from src.core.http.errors import ConflictError, NotFoundError
from src.core.utils.pagination import parse_uuid
from src.models.identity import UserSession
from src.services.people.security.sessions_view import _mine, _session, sessions, state


def revoke(session, ident: Any, *, principal) -> dict[str, Any]:
    """Sign one device out. The button the enforcement makes real.

    Refuses the one you are using unless it is asked for by name — see
    `revoke_others` for the sweep, and the module note for why.
    """
    row = _own_session(session, ident, principal=principal)

    if state(row) != "ACTIVE":
        raise ConflictError(
            f"That session is already {state(row).lower()}.",
            details={"state": state(row)},
        )

    row.revoked_at = now()
    row.is_current = False
    audit.record(
        session,
        action="session.revoke",
        resource_type="session",
        resource_id=row.id,
        resource_label=row.device or "session",
        principal=principal,
        # The device and where from, never the token: an audit row carrying a
        # session id would be a credential in the ledger.
        before={"device": row.device, "ip_address": row.ip_address},
        metadata={
            "self": bool(principal.session_id) and row.token_id == principal.session_id
        },
    )
    session.commit()
    return _session(row, principal=principal)


def revoke_others(session, *, principal) -> dict[str, Any]:
    """Sign out everywhere else, keeping this one.

    The action somebody takes when they think their password is known, and the
    reason it excludes the current session is practical rather than cautious:
    an operation that signed you out too would make its own result impossible
    to look at.
    """
    rows = [
        row
        for row in session.scalars(_mine(principal).where(UserSession.revoked_at.is_(None)))
        if state(row) == "ACTIVE" and row.token_id != principal.session_id
    ]

    moment = now()
    for row in rows:
        row.revoked_at = moment
        row.is_current = False

    if rows:
        audit.record(
            session,
            action="session.revoke_others",
            resource_type="session",
            resource_id=principal.user_id,
            resource_label=f"{len(rows)} sessions",
            principal=principal,
            after={"revoked": len(rows), "devices": sorted({row.device or "" for row in rows})},
        )
    session.commit()
    return {"revoked": len(rows), **sessions(session, principal=principal)}


def _own_session(session, ident: Any, *, principal) -> UserSession:
    """One of my sessions, or a 404 that does not say whose it was."""
    row = session.get(UserSession, parse_uuid(ident, field="session id"))
    if row is None or row.user_id != principal.user_id:
        raise NotFoundError("That session does not exist.", details={"id": str(ident)})
    return row
