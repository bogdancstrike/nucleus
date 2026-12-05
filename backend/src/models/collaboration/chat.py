"""Collaboration: team chat, read markers, and the wiki (§36, §47–49).

Three ideas hold this module together.

* **A message is a comment.** A channel is one more thing that can be talked
  about, so its messages are rows in `comments` with `resource_type =
  'chat_channel'` — the same mentions, replies, reactions, attachments, edit
  and delete rules a ticket's conversation has. Two message tables would be two
  sets of those rules, and they would drift.
* **"Read up to here" is one row per person per conversation**, for a channel
  and a record's thread alike (`thread_reads`). Unread counts, the "new"
  divider and "seen by" are all questions about that one timestamp.
* **A wiki page is a list of blocks**, the same shape the report builder
  composes, saved whole. Every save writes a revision so history can be read
  and restored; links to records are rows so a record page can ask "which
  pages mention me?" with an index rather than a scan of every page body.
"""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import Boolean, DateTime, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin, fk, uuid_pk


class ChatChannel(Base, TimestampMixin):
    """A room people talk in: a named channel, or a direct conversation.

    `direct_key` is the sorted pair of user ids for a DM, unique, so opening a
    conversation with somebody twice finds the first one rather than making a
    second room with the same two people in it.
    """

    __tablename__ = "chat_channels"

    id: Mapped[UUID] = uuid_pk()
    name: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    topic: Mapped[str | None] = mapped_column(String(240))
    #: CHANNEL | DIRECT
    kind: Mapped[str] = mapped_column(String(16), default="CHANNEL", nullable=False, index=True)
    #: PUBLIC | PRIVATE. A direct conversation is always PRIVATE.
    visibility: Mapped[str] = mapped_column(String(16), default="PUBLIC", nullable=False, index=True)
    direct_key: Mapped[str | None] = mapped_column(String(80), unique=True)
    created_by_id: Mapped[UUID | None] = fk("users.id")
    organization_id: Mapped[UUID | None] = fk("organizations.id")
    last_message_at: Mapped[Any | None] = mapped_column(DateTime(timezone=True), index=True)
    archived_at: Mapped[Any | None] = mapped_column(DateTime(timezone=True), index=True)

    members = relationship("ChatMember", back_populates="channel", lazy="selectin",
                           cascade="all, delete-orphan")


class ChatMember(Base, TimestampMixin):
    """Somebody in a channel. Owners may rename it and manage its members."""

    __tablename__ = "chat_members"
    __table_args__ = (UniqueConstraint("channel_id", "user_id", name="uq_chat_members_channel_user"),)

    id: Mapped[UUID] = uuid_pk()
    channel_id: Mapped[UUID] = fk("chat_channels.id", nullable=False, ondelete="CASCADE")
    user_id: Mapped[UUID] = fk("users.id", nullable=False, ondelete="CASCADE")
    #: OWNER | MEMBER
    role: Mapped[str] = mapped_column(String(16), default="MEMBER", nullable=False)
    muted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    channel = relationship("ChatChannel", back_populates="members")
    user = relationship("User", foreign_keys=[user_id], lazy="joined")


class ThreadRead(Base, TimestampMixin):
    """How far one person has read one conversation — a channel or a record's."""

    __tablename__ = "thread_reads"
    __table_args__ = (
        UniqueConstraint("user_id", "resource_type", "resource_id", name="uq_thread_reads_user_thread"),
    )

    id: Mapped[UUID] = uuid_pk()
    user_id: Mapped[UUID] = fk("users.id", nullable=False, ondelete="CASCADE")
    resource_type: Mapped[str] = mapped_column(String(48), nullable=False, index=True)
    resource_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    last_read_at: Mapped[Any] = mapped_column(DateTime(timezone=True), nullable=False)
