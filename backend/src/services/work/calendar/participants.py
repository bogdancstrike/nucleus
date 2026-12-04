"""Whose answer an invitation carries."""

from __future__ import annotations

from typing import Any


def _answers_kept(wanted: Any, current: Any, principal) -> list[dict[str, Any]] | None:
    """Everybody's answer is their own: an organiser lists people, not their replies.

    The participant list arrived with a `response` per person, and it was
    stored as sent — so an organiser could mark a colleague "accepted" for a
    meeting they never saw. The organiser's own answer is theirs to give;
    everybody else keeps what they last said (`respond`), or has not answered.
    """
    if not wanted:
        return wanted
    me = str(getattr(principal, "user_id", "") or "")
    said = {
        str(entry.get("user_id")): entry.get("response")
        for entry in (current or []) if isinstance(entry, dict)
    }
    kept = []
    for entry in wanted:
        person = str(entry.get("user_id"))
        if person != me:
            entry = {**entry, "response": said.get(person) or "NEEDS_ACTION"}
        kept.append(entry)
    return kept
