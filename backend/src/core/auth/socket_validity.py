"""Whether a live socket's credential is still good: token expiry and session revocation."""

from __future__ import annotations

from typing import Any


def still_valid(claims: dict[str, Any], *, at: float | None = None) -> bool:
    """Whether the credential a socket opened with is still good.

    Checked at every heartbeat, not only at connect: the token expires and a
    session can be signed out from `/settings/security`, and a socket that
    outlived both kept receiving the person's notifications. The client
    reconnects with a fresh token when the server closes it.
    """
    import time

    from src.config import Config

    moment = time.time() if at is None else at
    try:
        expires = float(claims.get("exp") or 0)
    except (TypeError, ValueError):
        expires = 0.0
    if expires and expires + Config.JWT_LEEWAY_SECONDS < moment:
        return False
    sid = str(claims.get("sid") or "")
    if not sid:
        return True
    from sqlalchemy import select

    from src.core.data.db import session_scope
    from src.models.identity import UserSession

    try:
        with session_scope() as session:
            revoked = session.scalar(
                select(UserSession.revoked_at).where(UserSession.token_id == sid)
            )
    except Exception:  # noqa: BLE001 - a database blip must not drop every socket
        return True
    return revoked is None
