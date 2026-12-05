"""Composing and editing messages."""

from __future__ import annotations

from typing import Any

from src.core import audit
from src.core.utils.clock import now
from src.core.http.errors import ValidationError
from src.models.content import EmailMessage, EmailThread
from src.services.collaboration.mail.rows import MAX_SUBJECT, _me, _recount, _thread_row
from src.services.collaboration.mail.serializers import _as_html, _next_ref, _thread
from src.services.collaboration.mail.validation import _validated_message
from src.core.utils.value_cleaners import flag_of


def compose(session, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Write a new message — as a draft, or queued to go.

    A reply carries `thread_id` and joins that conversation; anything else
    starts one. The thread is the same table either way, which is why a reply
    is not a different endpoint.
    """
    me = _me(principal)
    data = payload if isinstance(payload, dict) else {}
    values = _validated_message(session, data)
    send = flag_of(data.get("send"), field="send")

    parent = None
    if data.get("thread_id"):
        parent = _thread_row(session, data["thread_id"], principal)

    subject = values["subject"] or (f"Re: {parent.subject}" if parent else "")
    if not subject:
        raise ValidationError("A message needs a subject.")

    if parent is None:
        parent = EmailThread(
            subject=subject,
            folder="DRAFTS" if not send else "OUTBOX",
            owner_id=me,
            organization_id=getattr(principal, "organization_id", None),
            created_at=now(),
        )
        session.add(parent)
        session.flush()

    message = EmailMessage(
        thread_id=parent.id,
        message_ref=_next_ref(session),
        subject=subject[:MAX_SUBJECT],
        from_name=getattr(principal, "full_name", None) or "Somebody",
        from_email=getattr(principal, "email", None) or "somebody@nucleus.local",
        to_recipients=values["to"],
        cc_recipients=values["cc"] or None,
        bcc_recipients=values["bcc"] or None,
        body_text=values["body"],
        body_html=_as_html(values["body"]),
        preview=values["body"][:400] or None,
        # OUTBOX and not SENT: nothing has transported it, and the folder is
        # the whole claim this row makes.
        folder="OUTBOX" if send else "DRAFTS",
        is_read=True,
        is_draft=not send,
        priority=values["priority"],
        sender_id=me,
        owner_id=me,
        sent_at=now() if send else None,
        created_at=now(),
    )
    session.add(message)
    session.flush()

    # A reply moves the conversation to where the reply now lives, so a thread
    # somebody answered is not still sitting in Drafts.
    if send and parent.folder in ("DRAFTS", "INBOX"):
        parent.folder = "OUTBOX"
        for item in parent.messages:
            if item.is_draft:
                continue
            item.folder = "OUTBOX"

    _recount(session, parent)
    audit.record(
        session,
        action="mail.send" if send else "mail.draft",
        resource_type="email_message",
        resource_id=message.id,
        resource_label=subject,
        principal=principal,
        after={"folder": message.folder, "to": values["to"]},
        activity=False,
    )
    return _thread(parent, messages=True)
