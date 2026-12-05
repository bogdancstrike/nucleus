"""Customers, projects, tasks, tickets, orders, devices and the calendar."""

from __future__ import annotations

from src.core.utils.facade import lazy

__getattr__, __dir__, __all__ = lazy(__name__, {
    "tickets": ("_customers", "_tickets"),
    "calendar": ("_calendar",),
    "projects": ("_projects",),
    "tasks": ("_tasks", "_cover_every_task_status", "_roll_up_task_counts"),
    "assembly": ("build", "_orders"),
    "devices": ("_devices",),
})
