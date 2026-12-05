"""The assistant's library: projects that group conversations, and saved prompts.

Both are private to their owner, as conversations are. A project carries its
own instructions, added to the system prompt of every conversation in it; a
saved prompt is text somebody reuses, ordered by when they last used it.
"""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import DateTime, Index, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, TimestampMixin, fk, uuid_pk

MAX_NAME = 80
MAX_TEXT = 4000


class AssistantProject(Base, TimestampMixin):
    """A set of conversations with instructions of its own."""

    __tablename__ = "assistant_projects"
    __table_args__ = (Index("ix_assistant_projects_user", "user_id", "updated_at"),)

    id: Mapped[UUID] = uuid_pk()
    user_id: Mapped[UUID] = fk("users.id", nullable=False, ondelete="CASCADE", index=False)
    name: Mapped[str] = mapped_column(String(MAX_NAME), nullable=False)
    instructions: Mapped[str] = mapped_column(Text, nullable=False, default="")


class AssistantPrompt(Base):
    """A prompt somebody saved to send again."""

    __tablename__ = "assistant_prompts"
    __table_args__ = (Index("ix_assistant_prompts_user", "user_id", "used_at"),)

    id: Mapped[UUID] = uuid_pk()
    user_id: Mapped[UUID] = fk("users.id", nullable=False, ondelete="CASCADE", index=False)
    title: Mapped[str] = mapped_column(String(MAX_NAME), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[Any] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    used_at: Mapped[Any | None] = mapped_column(DateTime(timezone=True))
