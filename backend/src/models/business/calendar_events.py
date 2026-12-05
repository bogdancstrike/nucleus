"""Calendar events (§19)."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, MetadataMixin, SoftDeleteMixin, TimestampMixin, fk, uuid_pk


class CalendarEvent(Base, TimestampMixin, SoftDeleteMixin, MetadataMixin):
    """Calendar module (§19). Recurrence is stored as an RRULE-shaped document
    plus a materialised `recurrence_until`, so a month view can range-scan
    without expanding every series."""

    __tablename__ = "calendar_events"

    id: Mapped[UUID] = uuid_pk()
    title: Mapped[str] = mapped_column(String(240), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(32), default="MEETING", index=True)
    status: Mapped[str] = mapped_column(String(24), default="CONFIRMED", index=True)
    location: Mapped[str | None] = mapped_column(String(200))
    starts_at: Mapped[Any] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    ends_at: Mapped[Any] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    all_day: Mapped[bool] = mapped_column(Boolean, default=False)
    organizer_id: Mapped[UUID | None] = fk("users.id")
    organization_id: Mapped[UUID | None] = fk("organizations.id")
    project_id: Mapped[UUID | None] = fk("projects.id")
    task_id: Mapped[UUID | None] = fk("tasks.id")
    #: [{user_id, name, response}] — inline because an attendee list is only
    #: ever read with its event.
    participants: Mapped[list[Any] | None] = mapped_column(JSONB)
    recurrence: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    recurrence_until: Mapped[Any | None] = mapped_column(DateTime(timezone=True), index=True)
    reminder_minutes: Mapped[int | None] = mapped_column(Integer)
    color: Mapped[str] = mapped_column(String(16), default="#5b5bd6")

    organizer = relationship("User", foreign_keys=[organizer_id], lazy="joined")
