"""Editing and removing a draft or sent message."""

from __future__ import annotations

from typing import Any

from src.core import audit
from src.core.utils.clock import now
from src.core.http.errors import ForbiddenError, ValidationError
from src.services.collaboration.mail.rows import _message_row, _recount
from src.services.collaboration.mail.serializers import _as_html, _message, _thread
from src.services.collaboration.mail.validation import _validated_message
from src.core.utils.value_cleaners import flag_of


def update_message(session, message_id: Any, payload: dict[str, Any], *, principal):
    """Edit a draft, or send it.

    Only a draft. A message that has been queued or received is a record of
    something that happened, and an editable one is a mailbox whose history
    cannot be trusted.
    """
    row = _message_row(session, message_id, principal)
    if not row.is_draft:
        raise ForbiddenError("Only a draft can be edited.")

    data = payload if isinstance(payload, dict) else {}
    values = _validated_message(session, data, partial=True)
    for name, column in (("subject", "subject"), ("body", "body_text"), ("priority", "priority")):
        if name in values:
            setattr(row, column, values[name])
    if "body" in values:
        row.body_html = _as_html(values["body"])
        row.preview = values["body"][:400] or None
    for name, column in (("to", "to_recipients"), ("cc", "cc_recipients"), ("bcc", "bcc_recipients")):
        if name in values:
            setattr(row, column, values[name] or None)

    if flag_of(data.get("send"), field="send"):
        if not row.to_recipients:
            raise ValidationError("A message needs at least one recipient before it goes.")
        row.is_draft = False
        row.folder = "OUTBOX"
        row.sent_at = now()
        parent = row.thread
        if parent is not None:
            parent.folder = "OUTBOX"

    session.flush()
    parent = row.thread
    if parent is not None:
        if row.subject and parent.message_count == 1:
            parent.subject = row.subject
        _recount(session, parent)
    audit.record(
        session,
        action="mail.send" if not row.is_draft else "mail.draft",
        resource_type="email_message",
        resource_id=row.id,
        resource_label=row.subject,
        principal=principal,
        activity=False,
    )
    return _thread(parent, messages=True) if parent is not None else _message(row)


def remove_message(session, message_id: Any, *, principal) -> dict[str, Any]:
    """Discard a draft. Only a draft — see `update_message`."""
    row = _message_row(session, message_id, principal)
    if not row.is_draft:
        raise ForbiddenError("Only a draft can be discarded.")
    parent = row.thread
    row.deleted_at = now()
    session.flush()
    if parent is not None:
        _recount(session, parent)
        # A thread whose only message was the draft is not a conversation.
        if parent.message_count == 0:
            parent.deleted_at = row.deleted_at
            session.flush()
    return {"deleted": True, "id": str(row.id)}
