"""Folder counts and labels for the mailbox sidebar."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import func, select

from src.core.vocabulary import EMAIL_FOLDER
from src.models.content import EmailThread


def _folder_counts(session, me: UUID) -> list[dict[str, Any]]:
    """Every folder, its size and its unread count — in one query.

    Ordered by the declared vocabulary rather than by the counts, so the
    sidebar does not reorder itself as mail arrives. A folder with nothing in
    it is still listed: an empty Drafts is information, and a sidebar that
    hides folders until they fill teaches nobody where anything goes.
    """
    rows = session.execute(
        select(
            EmailThread.folder,
            func.count().label("total"),
            func.coalesce(func.sum(EmailThread.unread_count), 0).label("unread"),
        )
        .where(EmailThread.owner_id == me, EmailThread.deleted_at.is_(None))
        .group_by(EmailThread.folder)
    ).all()
    found = {row.folder: (int(row.total), int(row.unread)) for row in rows}
    return [
        {
            "key": name,
            "total": found.get(name, (0, 0))[0],
            "unread": found.get(name, (0, 0))[1],
        }
        for name in EMAIL_FOLDER
    ]


def _labels(session, me: UUID, folder: str) -> list[dict[str, Any]]:
    """The labels in use *in this folder*, with how many threads carry each.

    Read from the rows rather than from a catalogue: a label list offering
    twelve names when three are used is a filter that mostly returns nothing.

    Counted within the folder, and not across the mailbox, because that is the
    folder the filter will search. A mailbox-wide count beside a folder-scoped
    filter promises rows the click cannot find — which is worse than no count
    at all, because the reader concludes the filter is broken.
    """
    rows = session.scalars(
        select(EmailThread.labels).where(
            EmailThread.owner_id == me,
            EmailThread.folder == folder,
            EmailThread.deleted_at.is_(None),
            EmailThread.labels.isnot(None),
        )
    ).all()
    counts: dict[str, int] = {}
    for labels in rows:
        for label in labels or []:
            counts[str(label)] = counts.get(str(label), 0) + 1
    return [
        {"key": key, "count": count}
        for key, count in sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
    ]
