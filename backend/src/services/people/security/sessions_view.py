"""The reader's sessions: list, revoke, revoke the others."""

from __future__ import annotations

from typing import Any

from sqlalchemy import Select, select

from src.core.utils.clock import iso, now
from src.models.identity import UserSession

#: How far back the sign-in history reaches on this page.
#:
#: Not a retention policy — nothing is deleted — but a window: "have there been
#: failed sign-ins" is a question about the recent past, and a list going back
#: two years buries this week's under four hundred rows.
HISTORY_DAYS = 90


#: How many failures in the window before the page leads with them.
#:
#: One failed sign-in is a typo. Three from an address you do not recognise is
#: worth a sentence at the top of the page rather than a row two scrolls down.
FAILURES_WORTH_SAYING = 3


def _mine(principal) -> Select:
    return select(UserSession).where(UserSession.user_id == principal.user_id)


def expired(row) -> bool:
    """Whether the token behind this session has run out.

    Derived, because `expires_at` is a moment and "expired" is a comparison —
    and a session that has quietly expired is *not* the same as one somebody
    signed out, which is the distinction the page has to draw.
    """
    return bool(row.expires_at and row.expires_at <= now())


def state(row) -> str:
    """What one session is, in one word.

    Three outcomes and they are not interchangeable: `REVOKED` is somebody's
    decision, `EXPIRED` is time passing, `ACTIVE` is a live sign-in. A page
    showing "inactive" for the first two would be hiding the only one anybody
    acted on.
    """
    if row.revoked_at is not None:
        return "REVOKED"
    if expired(row):
        return "EXPIRED"
    return "ACTIVE"


def _session(row, *, principal) -> dict[str, Any]:
    """One session as the reader sees it."""
    situation = state(row)
    return {
        "id": str(row.id),
        # Never the token id itself: it is the identity of a live credential,
        # and a page that printed it would put it in a screenshot (§76).
        "device": row.device or "Unknown",
        "user_agent": row.user_agent,
        "ip_address": row.ip_address,
        "location": row.location,
        "state": situation,
        # Derived from *this request*, not from the stored column: which
        # session you are reading the page from is a fact about the request.
        "current": bool(principal.session_id) and row.token_id == principal.session_id,
        "trusted": row.trusted,
        "signed_in_at": iso(row.created_at),
        "last_seen_at": iso(row.last_seen_at),
        "expires_at": iso(row.expires_at),
        "revoked_at": iso(row.revoked_at),
        # A live session is the only one there is anything to do about.
        "can_revoke": situation == "ACTIVE",
    }


def sessions(session, *, principal) -> dict[str, Any]:
    """Every sign-in on this account, the live ones first."""
    rows = session.scalars(
        _mine(principal).order_by(
            UserSession.revoked_at.is_(None).desc(),
            UserSession.last_seen_at.desc().nullslast(),
        )
    ).all()

    listed = [_session(row, principal=principal) for row in rows]
    return {
        "items": listed,
        "total": len(listed),
        "active": sum(1 for item in listed if item["state"] == "ACTIVE"),
        # Whether the page can say "you are signed in on three other devices",
        # which is the sentence somebody scans for.
        "others": sum(
            1 for item in listed if item["state"] == "ACTIVE" and not item["current"]
        ),
        # Said out loud, because a page listing sessions with no "this is the
        # one you are using" is a page nobody can act on safely. Empty when
        # the token carried no session claim — a machine credential.
        "current_known": bool(principal.session_id),
    }
