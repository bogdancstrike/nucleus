"""Suggested insights over tickets, projects, tasks and devices."""

from __future__ import annotations

from typing import Any

from src.services.analytics.insights.suggestions.builders import (
    _chart, _kpi, _map, _note, _records, _scalar, _steps,
)

_OPEN_TICKETS = {"status": "OPEN,ASSIGNED,IN_PROGRESS,WAITING_CUSTOMER,ESCALATED"}
_OPEN_TASKS = {"status": "NEW,ASSIGNED,IN_PROGRESS,BLOCKED,IN_REVIEW"}
_WEEK = {"field": "created_at", "granularity": "week"}

TICKETS: list[dict[str, Any]] = [
    {"question": "How is support keeping up?", "spec": {
        "title": "Support at a glance",
        "summary": "Volume, SLA and satisfaction over the last 90 days — and where the tickets come from.",
        "blocks": [
            _kpi("New tickets · 90 days", "ticket", period="last_90_days", compare=True),
            _kpi("SLA breached", "ticket", filters={"sla_breached": "true"}, period="last_90_days"),
            _scalar("gauge", "Satisfaction", "ticket", {"aggregation": "avg", "field": "satisfaction"},
                    period="last_90_days", max=5, hint="average score out of 5"),
            _chart("line", "Tickets per week", "ticket", [_WEEK], period="last_90_days", width="full"),
            _chart("bar", "Open work by priority", "ticket", ["priority"], filters=_OPEN_TICKETS),
            _chart("donut", "Where tickets come from", "ticket", ["channel"], period="last_90_days"),
            _chart("heatmap", "Status by priority", "ticket", ["priority", "status"], period="last_90_days"),
            _map("Customers raising tickets, by city", "ticket", "count", period="last_90_days"),
            _records("list", "Breached, most recent", "ticket", ["subject", "reference", "priority", "status"],
                     sort="created_at", filters={"sla_breached": "true"}, width="half"),
            _records("timeline", "Latest tickets", "ticket", ["subject", "status", "created_at"],
                     sort="created_at", width="half"),
        ]}},
]

PROJECTS: list[dict[str, Any]] = [
    {"question": "Which projects are at risk, and how is the budget holding?", "spec": {
        "title": "Portfolio health",
        "summary": "Health, budget against spend, and the projects that need attention.",
        "blocks": [
            _kpi("Projects", "project"),
            _kpi("Budget", "project", {"aggregation": "sum", "field": "budget"}, fmt="currency"),
            _scalar("bullet", "Spent against budget", "project", {"aggregation": "sum", "field": "spent"},
                    fmt="currency", hint="all projects"),
            _chart("status_grid", "Health", "project", ["health"], width="full"),
            _chart("bar", "Budget and spend by status", "project", ["status"],
                   [{"aggregation": "sum", "field": "budget"}, {"aggregation": "sum", "field": "spent"}],
                   fmt="currency"),
            _chart("sankey", "From status to health", "project", ["status", "health"]),
            _map("Where the budget sits", "project", "budget", fmt="currency"),
            _records("table", "At risk or off track", "project", ["code", "name", "health", "progress", "due_date"],
                     sort="due_date", order="asc", filters={"health": "AT_RISK,OFF_TRACK"}, limit=8),
            _note("info", "Reading health", "On track, at risk and off track are set by each project's lead at the "
                  "weekly review — a change here is a conversation, not a calculation."),
        ]}},
]

TASKS: list[dict[str, Any]] = [
    {"question": "What is the team working on, and what is blocked?", "spec": {
        "title": "Work in flight",
        "summary": "Open work by status and priority, hours logged, and what is stuck.",
        "blocks": [
            _kpi("In progress", "task", filters={"status": "IN_PROGRESS,IN_REVIEW"}),
            _kpi("Blocked", "task", filters={"status": "BLOCKED"}),
            _kpi("Hours logged · 30 days", "task", {"aggregation": "sum", "field": "logged_hours"},
                 period="last_30_days", fmt="duration"),
            _chart("funnel", "From new to done", "task", ["status"], width="half"),
            _chart("pie", "Open work by priority", "task", ["priority"], filters=_OPEN_TASKS),
            _chart("stat_group", "Open work by priority", "task", ["priority"], filters=_OPEN_TASKS, width="full"),
            _chart("calendar", "Tasks created per day", "task", [{"field": "created_at", "granularity": "day"}],
                   period="last_365_days"),
            _records("list", "Blocked tasks", "task", ["title", "reference", "priority", "due_date"],
                     sort="due_date", order="asc", filters={"status": "BLOCKED"}, width="half"),
            _steps("Unblocking", ("Name the blocker", "Every blocked task says what it waits on.", "done"),
                   ("Ask the owner", "Most blockers are one message away.", "current"),
                   ("Escalate past three days", "Raise it at stand-up.", "todo")),
        ]}},
]

DEVICES: list[dict[str, Any]] = [
    {"question": "How healthy is the device fleet?", "spec": {
        "title": "Fleet health",
        "summary": "Status, errors and battery across the fleet, and where the devices are.",
        "blocks": [
            _kpi("Devices", "device"),
            _kpi("Errors reported", "device", {"aggregation": "sum", "field": "error_count"}),
            _scalar("gauge", "Average battery", "device", {"aggregation": "avg", "field": "battery_percent"},
                    fmt="percent", max=100),
            _map("Devices by city", "device", "errors"),
            _chart("donut", "By status", "device", ["status"]),
            _chart("bar", "Errors by kind", "device", ["kind"], [{"aggregation": "sum", "field": "error_count"}]),
            _chart("radar", "Kinds, three ways", "device", ["kind"],
                   ["count", {"aggregation": "sum", "field": "error_count"},
                    {"aggregation": "avg", "field": "battery_percent"}], width="full"),
            _records("table", "Lowest battery", "device", ["name", "kind", "status", "battery_percent", "location"],
                     sort="battery_percent", order="asc", limit=8),
        ]}},
]
