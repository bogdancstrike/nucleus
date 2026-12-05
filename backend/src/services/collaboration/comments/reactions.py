"""Reacting to a comment, and removing a comment."""

from __future__ import annotations

from typing import Any

from src.core import audit
from src.core.utils.clock import now
from src.core.http.errors import ValidationError
from src.services.collaboration.comments.access import _own, _readable, _resource_of
from src.services.collaboration.comments.comment_rows import _serialize
from src.services.collaboration.comments.signals import _announce, _audited
from src.services.collaboration.comments.targets import REACTIONS
from src.services.collaboration.comments.thread_facts import _names


def remove(session, comment_id: Any, *, principal) -> dict[str, Any]:
    """Withdraw a comment. Soft, so the audit trail keeps what was said."""
    row = _own(session, comment_id, principal)
    row.deleted_at = now()
    resource = _resource_of(row, principal)
    if _audited(resource):
        audit.record(
            session, action="DELETE", resource_type=row.resource_type,
            resource_id=row.resource_id, principal=principal,
            before={"comment": row.body[:500]},
            message="deleted a comment", activity=False,
        )
    session.flush()
    _announce(session, resource, row.resource_id, "deleted", row, principal)
    return {"deleted": True, "id": str(row.id)}


def react(session, comment_id: Any, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Add or take back one reaction. Anybody who may read the line may react."""
    emoji = str((payload or {}).get("emoji") or "")
    if emoji not in REACTIONS:
        raise ValidationError(
            "That reaction is not one of the offered ones.",
            details={"field": "emoji", "allowed": list(REACTIONS)},
        )
    row = _readable(session, comment_id, principal)
    reactions = {key: list(value) for key, value in (row.reactions or {}).items()}
    people = reactions.get(emoji, [])
    me_id = str(principal.user_id)
    if me_id in people:
        people.remove(me_id)
    else:
        people.append(me_id)
    if people:
        reactions[emoji] = people
    else:
        reactions.pop(emoji, None)
    # A new dict, so SQLAlchemy sees the change to a JSONB column.
    row.reactions = reactions or None
    session.flush()
    _announce(session, _resource_of(row, principal), row.resource_id, "reaction", row, principal)
    return _serialize(row, principal, names=_names(session, [row]))
