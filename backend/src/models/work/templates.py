"""Reusable work shapes: task templates, recurrence rules and per-lane WIP limits (§65)."""

from __future__ import annotations

from typing import Any
from uuid import UUID
from sqlalchemy import Boolean, Date, DateTime, Index, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, SoftDeleteMixin, TimestampMixin, fk, uuid_pk


class TaskTemplate(Base, TimestampMixin, SoftDeleteMixin):
    """A task that has not happened yet."""

    __tablename__ = "task_templates"

    id: Mapped[UUID] = uuid_pk()
    name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    kind: Mapped[str] = mapped_column(String(24), default="TASK")
    priority: Mapped[str] = mapped_column(String(16), default="NORMAL")
    estimate_hours: Mapped[Any | None] = mapped_column(Numeric(8, 2))
    story_points: Mapped[Any | None] = mapped_column(Numeric(5, 1))
    checklist: Mapped[list[Any] | None] = mapped_column(JSONB)
    labels: Mapped[list[str] | None] = mapped_column(ARRAY(String(48)))
    cover_color: Mapped[str | None] = mapped_column(String(16))
    #: How long after creation the copy is due, in days. `None` is no due date.
    due_in_days: Mapped[int | None] = mapped_column(Integer)
    usage_count: Mapped[int] = mapped_column(Integer, default=0, server_default="0", nullable=False)
    owner_id: Mapped[UUID | None] = fk("users.id")


class TaskRecurrence(Base, TimestampMixin):
    """Make the next one when the time comes.

    `frequency` is DAILY · WEEKLY · MONTHLY · CUSTOM; CUSTOM is "every
    `interval` `unit`s" (days or weeks). WEEKLY may name weekdays (0 = Monday).
    """

    __tablename__ = "task_recurrences"
    __table_args__ = (Index("ix_task_recurrence_due", "active", "next_run_at"),)

    id: Mapped[UUID] = uuid_pk()
    #: The task copied each time — the one the rule was set on. A rule outlives
    #: the occurrences it made; it does not outlive the task it copies.
    task_id: Mapped[UUID] = fk("tasks.id", ondelete="CASCADE", nullable=False)
    frequency: Mapped[str] = mapped_column(String(12), default="WEEKLY", nullable=False)
    interval: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    unit: Mapped[str] = mapped_column(String(8), default="DAY", nullable=False)
    weekdays: Mapped[list[int] | None] = mapped_column(ARRAY(Integer))
    month_day: Mapped[int | None] = mapped_column(Integer)
    until: Mapped[Any | None] = mapped_column(Date)
    next_run_at: Mapped[Any | None] = mapped_column(DateTime(timezone=True), index=True)
    last_run_at: Mapped[Any | None] = mapped_column(DateTime(timezone=True))
    occurrences: Mapped[int] = mapped_column(Integer, default=0, server_default="0", nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true", nullable=False)
    created_by_id: Mapped[UUID | None] = fk("users.id")


class TaskLaneSetting(Base):
    """A work-in-progress limit for one column of the task board."""

    __tablename__ = "task_lane_settings"

    status: Mapped[str] = mapped_column(String(24), primary_key=True)
    wip_limit: Mapped[int | None] = mapped_column(Integer)
    updated_at: Mapped[Any | None] = mapped_column(DateTime(timezone=True))
