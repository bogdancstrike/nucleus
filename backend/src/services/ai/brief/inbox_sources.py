"""Brief sources for what arrived for this person: mentions, mail, notifications."""

from __future__ import annotations

from datetime import timedelta

from sqlalchemy import func, select

from src.services.ai.brief.brief_items import Brief, plural


def mentions(brief: Brief) -> None:
    """Comments that mentioned this person in the last week."""
    from src.models.content import Comment

    recent = (Comment.mentions.any(str(brief.me)), Comment.created_at > brief.moment - timedelta(days=7))
    # Columns, not the entity: a brief should not depend on every column the
    # comments table has grown.
    rows = brief.session.execute(
        select(Comment.body, Comment.resource_type, Comment.resource_id).where(*recent)
        .order_by(Comment.created_at.desc()).limit(3)
    ).all()
    n = brief.session.scalar(select(func.count()).select_from(Comment).where(*recent)) or 0
    brief.add("mentions", n, f"{plural(n, 'mention')} this week", "/notifications", 60,
              [{"label": (c.body or "")[:80], "link": f"/{c.resource_type}s/{c.resource_id}"} for c in rows])


def mail(brief: Brief) -> None:
    """Unread inbox conversations, important ones first and ranked higher."""
    from src.models.content import EmailThread

    if not brief.principal.can("mail.access"):
        return
    session = brief.session
    unread = (EmailThread.owner_id == brief.me, EmailThread.folder == "INBOX", EmailThread.unread_count > 0)
    n = session.scalar(select(func.count()).select_from(EmailThread).where(*unread)) or 0
    important = session.scalar(select(func.count()).select_from(EmailThread).where(
        *unread, EmailThread.is_important.is_(True))) or 0
    rows = session.scalars(select(EmailThread).where(*unread).order_by(
        EmailThread.is_important.desc(), EmailThread.last_message_at.desc()).limit(3)).all()
    title = f"{plural(n, 'unread conversation')}" + (f", {important} marked important" if important else "")
    brief.add("mail", n, title, "/mail?only=unread", 40 + (15 if important else 0),
              [{"label": t.subject, "link": f"/mail?thread={t.id}"} for t in rows])


def notifications(brief: Brief) -> None:
    """Unread notifications, as one line."""
    from src.models.platform import Notification

    n = brief.session.scalar(select(func.count()).select_from(Notification).where(
        Notification.user_id == brief.me, Notification.is_read.is_(False))) or 0
    brief.add("notifications", n, f"{plural(n, 'unread notification')}", "/notifications", 30)
