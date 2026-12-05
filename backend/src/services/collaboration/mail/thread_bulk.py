"""Acting on many threads at once: read, star, move, label."""

from __future__ import annotations

from typing import Any

from src.core import audit
from src.core.utils.clock import now
from src.core.http.errors import ValidationError
from src.core.utils.pagination import parse_uuid
from src.models.content import EmailThread
from src.services.collaboration.mail.rows import _me, _owned, _recount
from src.services.collaboration.mail.validation import _movable, _one_label
from src.core.utils.cleaners import string_of


def bulk(session, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """One action, applied to the threads somebody selected.

    Its own endpoint rather than a loop of `PUT`s in the browser: fifty
    round trips for one gesture, each able to fail on its own, is a bulk
    action that leaves the list in a state nobody chose.
    """
    me = _me(principal)
    data = payload if isinstance(payload, dict) else {}
    ids = [parse_uuid(item, field="ids") for item in (data.get("ids") or [])]
    if not ids:
        raise ValidationError("Choose some threads first.")
    if len(ids) > 500:
        raise ValidationError("At most 500 threads at a time.")

    action = string_of(data.get("action"), field="action").strip().upper()
    rows = session.scalars(_owned(me).where(EmailThread.id.in_(ids))).unique().all()
    # Silently ignoring the ones that are not this reader's would be the same
    # disclosure as saying which: the count is what comes back.
    stamp = now()

    for row in rows:
        if action == "READ" or action == "UNREAD":
            read = action == "READ"
            for message in row.messages:
                message.is_read = read
                message.read_at = stamp if read else None
            _recount(session, row)
        elif action == "STAR" or action == "UNSTAR":
            row.is_starred = action == "STAR"
        elif action == "MOVE":
            row.folder = _movable(data.get("folder"))
            for message in row.messages:
                message.folder = row.folder
        elif action == "LABEL":
            label = _one_label(data.get("label"))
            row.labels = sorted({*(row.labels or []), label})
        elif action == "UNLABEL":
            label = _one_label(data.get("label"))
            row.labels = [item for item in (row.labels or []) if item != label] or None
        else:
            raise ValidationError(
                "Unknown bulk action.",
                details={
                    "action": action,
                    "allowed": ["READ", "UNREAD", "STAR", "UNSTAR", "MOVE", "LABEL", "UNLABEL"],
                },
            )

    session.flush()
    audit.record(
        session,
        action="mail.bulk",
        resource_type="email_thread",
        resource_id=None,
        resource_label=f"{len(rows)} thread(s)",
        principal=principal,
        metadata={"action": action, "count": len(rows)},
        message=f"{action.lower()} on {len(rows)} thread(s)",
        activity=False,
    )
    return {"changed": len(rows), "action": action}
