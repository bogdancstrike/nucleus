"""A folder of threads with counts and labels, and one thread."""

from __future__ import annotations

from typing import Any

from sqlalchemy import func, or_, select

from src.core.utils.clock import now
from src.core.http.errors import ValidationError
from src.core.utils.pagination import Page, envelope
from src.core.vocabulary import EMAIL_PRIORITY
from src.models.content import EmailThread
from src.services.collaboration.mail.rows import (
    MOVABLE,
    _me,
    _owned,
    _recount,
    _thread_row,
)
from src.services.collaboration.mail.serializers import _thread
from src.services.collaboration.mail.validation import _folder
from src.services.collaboration.mail.mailbox_counts import _folder_counts, _labels


def threads(session, args, page: Page, *, principal) -> dict[str, Any]:
    """One folder of this reader's mailbox, newest first.

    The folder counts come with it, computed over the whole mailbox in one
    query rather than per folder: a sidebar that asked for seven counts would
    be seven round trips to draw a list of seven words (§71).
    """
    me = _me(principal)
    folder = _folder(args.get("folder"), default="INBOX")

    statement = _owned(me).where(EmailThread.folder == folder)

    term = str(args.get("q") or "").strip()
    if term:
        if len(term) > 200:
            raise ValidationError("A mailbox search is at most 200 characters.")
        like = f"%{term.lower()}%"
        # Subject and snippet only. Searching bodies means a join to messages
        # on every keystroke; the snippet is the first 200 characters of the
        # latest one, which is what somebody is usually remembering.
        statement = statement.where(
            or_(
                func.lower(EmailThread.subject).like(like),
                func.lower(EmailThread.snippet).like(like),
            )
        )

    label = str(args.get("label") or "").strip()
    if label:
        statement = statement.where(EmailThread.labels.any(label))

    if str(args.get("starred") or "") in ("1", "true", "True"):
        statement = statement.where(EmailThread.is_starred.is_(True))
    if str(args.get("unread") or "") in ("1", "true", "True"):
        statement = statement.where(EmailThread.unread_count > 0)

    total = int(session.scalar(select(func.count()).select_from(statement.subquery())) or 0)
    rows = session.scalars(
        statement.order_by(
            EmailThread.last_message_at.desc().nullslast(),
            EmailThread.created_at.desc(),
        )
        .offset(page.offset)
        .limit(page.page_size)
    ).unique().all()

    # `envelope` and not a dict of its own: every list in this platform is
    # paginated the same way, and a second shape here would be a second thing
    # the frontend's client has to understand.
    return envelope(
        [_thread(row) for row in rows],
        total,
        page,
        folder=folder,
        folders=_folder_counts(session, me),
        labels=_labels(session, me, folder),
        priorities=list(EMAIL_PRIORITY),
        movable=list(MOVABLE),
    )


def thread(session, thread_id: Any, args, *, principal) -> dict[str, Any]:
    """One thread with its messages, oldest first — and marked read.

    Marking on read is honest: these messages *were* on screen. `?peek=1`
    reads without marking, for the places that show a thread without somebody
    looking at it.
    """
    row = _thread_row(session, thread_id, principal)
    peek = str((args or {}).get("peek") or "") in ("1", "true", "True")

    if not peek and row.unread_count:
        stamp = now()
        for message in row.messages:
            if not message.is_read:
                message.is_read = True
                message.read_at = stamp
        _recount(session, row)

    return _thread(row, messages=True)
