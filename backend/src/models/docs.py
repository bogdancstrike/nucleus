"""The wiki: spaces, pages, revisions and links between pages (§47)."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import DateTime, Double, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, SoftDeleteMixin, TimestampMixin, fk, uuid_pk


class DocSpace(Base, TimestampMixin, SoftDeleteMixin):
    """A top-level shelf of pages: Engineering, Operations, Meetings…"""

    __tablename__ = "doc_spaces"

    id: Mapped[UUID] = uuid_pk()
    key: Mapped[str] = mapped_column(String(48), nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(String(400))
    icon: Mapped[str | None] = mapped_column(String(16))
    color: Mapped[str] = mapped_column(String(16), default="#2457D6")
    #: GENERAL | MEETINGS — where "Take notes" files a meeting's page.
    kind: Mapped[str] = mapped_column(String(16), default="GENERAL", nullable=False, index=True)
    position: Mapped[float] = mapped_column(Double, default=0, nullable=False)
    created_by_id: Mapped[UUID | None] = fk("users.id")


class DocPage(Base, TimestampMixin, SoftDeleteMixin):
    """One page of the wiki, nested under a parent within its space.

    `blocks` is the whole body, saved together. `plain_text` is derived from it
    on every save so search is a single indexed column rather than a walk
    through JSON. `position` is sparse and fractional among siblings, so a drag
    writes one row.
    """

    __tablename__ = "doc_pages"

    id: Mapped[UUID] = uuid_pk()
    space_id: Mapped[UUID] = fk("doc_spaces.id", nullable=False, ondelete="CASCADE")
    parent_id: Mapped[UUID | None] = fk("doc_pages.id", ondelete="CASCADE")
    title: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    icon: Mapped[str | None] = mapped_column(String(16))
    position: Mapped[float] = mapped_column(Double, default=0, nullable=False, index=True)
    blocks: Mapped[list[Any]] = mapped_column(JSONB, nullable=False, default=list)
    plain_text: Mapped[str] = mapped_column(Text, nullable=False, default="")
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    template: Mapped[str | None] = mapped_column(String(32))
    #: Meeting notes: the calendar event they were taken in.
    event_id: Mapped[UUID | None] = fk("calendar_events.id")
    created_by_id: Mapped[UUID | None] = fk("users.id")
    updated_by_id: Mapped[UUID | None] = fk("users.id")

    created_by = relationship("User", foreign_keys=[created_by_id], lazy="joined")
    updated_by = relationship("User", foreign_keys=[updated_by_id], lazy="joined")


class DocRevision(Base):
    """A page as it stood after one save — what history lists and restores."""

    __tablename__ = "doc_revisions"
    __table_args__ = (UniqueConstraint("page_id", "version", name="uq_doc_revisions_page_version"),)

    id: Mapped[UUID] = uuid_pk()
    page_id: Mapped[UUID] = fk("doc_pages.id", nullable=False, ondelete="CASCADE")
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    blocks: Mapped[list[Any]] = mapped_column(JSONB, nullable=False, default=list)
    note: Mapped[str | None] = mapped_column(String(200))
    author_id: Mapped[UUID | None] = fk("users.id")
    created_at: Mapped[Any] = mapped_column(DateTime(timezone=True), nullable=False, index=True)

    author = relationship("User", foreign_keys=[author_id], lazy="joined")


class DocLink(Base, TimestampMixin):
    """A page ↔ record link, so the record can show the pages about it.

    `source` says how it came to be: MANUAL from the page's "Link a record",
    MENTION from a record block in the body (kept in step on every save), or
    ACTION from an action item that became a task.
    """

    __tablename__ = "doc_links"
    __table_args__ = (
        UniqueConstraint("page_id", "resource_type", "resource_id", name="uq_doc_links_page_record"),
    )

    id: Mapped[UUID] = uuid_pk()
    page_id: Mapped[UUID] = fk("doc_pages.id", nullable=False, ondelete="CASCADE")
    resource_type: Mapped[str] = mapped_column(String(48), nullable=False, index=True)
    resource_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    label: Mapped[str] = mapped_column(String(240), nullable=False, default="")
    source: Mapped[str] = mapped_column(String(16), nullable=False, default="MANUAL")
    created_by_id: Mapped[UUID | None] = fk("users.id")
