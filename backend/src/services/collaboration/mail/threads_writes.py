"""Changing threads: flags, folders, labels, in bulk, removal."""

from __future__ import annotations

from typing import Any

from src.core import audit
from src.core.utils.clock import now
from src.services.collaboration.mail.rows import _recount, _thread_row
from src.services.collaboration.mail.serializers import _thread
from src.services.collaboration.mail.validation import _movable, _validated_labels
from src.core.utils.value_cleaners import flag_of


def update_thread(session, thread_id: Any, payload: dict[str, Any], *, principal):
    """Star it, flag it, label it, or move it to another folder."""
    row = _thread_row(session, thread_id, principal)
    data = payload if isinstance(payload, dict) else {}
    before = {"folder": row.folder, "labels": list(row.labels or [])}

    if "is_starred" in data:
        row.is_starred = flag_of(data["is_starred"], field="is_starred")
    if "is_important" in data:
        row.is_important = flag_of(data["is_important"], field="is_important")
    if "labels" in data:
        row.labels = _validated_labels(data["labels"])
    if "folder" in data:
        row.folder = _movable(data["folder"])
        # The messages follow the thread. A thread in ARCHIVE whose messages
        # still say INBOX is a mailbox whose two halves disagree, and every
        # count computed from either one is then somebody's bug report.
        for message in row.messages:
            message.folder = row.folder
    if "is_read" in data:
        stamp = now()
        read = flag_of(data["is_read"], field="is_read")
        for message in row.messages:
            message.is_read = read
            message.read_at = stamp if read else None
        _recount(session, row)

    session.flush()
    if before["folder"] != row.folder:
        audit.record(
            session,
            action="mail.move",
            resource_type="email_thread",
            resource_id=row.id,
            resource_label=row.subject,
            principal=principal,
            before=before,
            after={"folder": row.folder, "labels": list(row.labels or [])},
            # Not in the activity feed: where somebody files their own mail is
            # nobody else's business, and a feed of it would drown everything
            # that is (§35).
            activity=False,
        )
    return _thread(row)


def remove_thread(session, thread_id: Any, *, principal) -> dict[str, Any]:
    """Bin it, or — if it is already in the bin — delete it for good.

    Two steps on purpose. A single irreversible delete on a mail client is the
    one gesture people most often regret, and a bin that a second press empties
    needs no confirmation dialog to be safe.
    """
    row = _thread_row(session, thread_id, principal)
    if row.folder != "TRASH":
        row.folder = "TRASH"
        for message in row.messages:
            message.folder = "TRASH"
        session.flush()
        return {"deleted": False, "folder": "TRASH", "id": str(row.id)}

    row.deleted_at = now()
    for message in row.messages:
        message.deleted_at = row.deleted_at
    session.flush()
    audit.record(
        session,
        action="mail.delete",
        resource_type="email_thread",
        resource_id=row.id,
        resource_label=row.subject,
        principal=principal,
        activity=False,
    )
    return {"deleted": True, "folder": "TRASH", "id": str(row.id)}
