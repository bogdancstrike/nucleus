"""Suggested insights over orders and customers."""

from __future__ import annotations

from typing import Any

from src.services.analytics.insights.suggestions.builders import (
    _chart, _kpi, _map, _note, _records, _scalar, _steps,
)

_REVENUE = {"aggregation": "sum", "field": "total"}
_MONTH = {"field": "placed_at", "granularity": "month"}
_WAITING = {"status": "PENDING,CONFIRMED,PROCESSING"}
_VALUE = {"aggregation": "sum", "field": "lifetime_value"}

ORDERS: list[dict[str, Any]] = [
    {"question": "How are sales trending this year?", "spec": {
        "title": "Sales this year",
        "summary": "Revenue and order volume over the last twelve months — by month, channel, status and city.",
        "blocks": [
            _kpi("Revenue · 90 days", "order", _REVENUE, fmt="currency", period="last_90_days", compare=True,
                 hint="against the 90 days before"),
            _kpi("Orders · 90 days", "order", period="last_90_days", compare=True),
            {**_chart("sparkline", "", "order", [_MONTH], [_REVENUE], period="last_365_days", width="third",
                      fmt="currency"), "label": "Revenue, month by month"},
            _chart("area", "Revenue by month", "order", [_MONTH], [_REVENUE], period="last_365_days",
                   width="full", fmt="currency"),
            _chart("bar", "Revenue by channel", "order", ["channel"], [_REVENUE], period="last_365_days",
                   fmt="currency"),
            _chart("donut", "Orders by status", "order", ["status"], period="last_365_days"),
            _map("Where the revenue comes from", "order", "revenue", period="last_365_days", fmt="currency"),
            _chart("leaderboard", "Busiest channels", "order", ["channel"], period="last_365_days", width="half"),
            _chart("treemap", "Revenue by payment state", "order", ["payment_status"], [_REVENUE],
                   period="last_365_days", fmt="currency"),
            _records("table", "Latest orders", "order", ["reference", "status", "channel", "total", "placed_at"],
                     sort="placed_at"),
        ]}},
    {"question": "Which orders are stuck before shipping?", "spec": {
        "title": "Orders waiting to ship",
        "summary": "Paid-for orders not yet on their way, oldest first, and what to do about them.",
        "blocks": [
            _note("warning", "What counts as stuck",
                  "Orders that are pending, confirmed or processing — paid for, not yet on their way."),
            _kpi("Waiting", "order", filters=_WAITING),
            _kpi("Value waiting", "order", _REVENUE, fmt="currency", filters=_WAITING),
            _scalar("progress", "Waiting, against 200 a week", "order", filters=_WAITING, max=200),
            _chart("funnel", "Where they wait", "order", ["status"], filters=_WAITING, width="half"),
            _chart("status_grid", "Payment state of what waits", "order", ["payment_status"], filters=_WAITING,
                   width="half"),
            _map("Where they are waiting", "order", "count"),
            _records("table", "Oldest first", "order", ["reference", "status", "payment_status", "total", "placed_at"],
                     sort="placed_at", order="asc", filters=_WAITING, limit=8),
            _steps("Clearing the queue",
                   ("Confirm payment", "Anything unpaid waits on the customer, not on us.", "done"),
                   ("Pick and pack the oldest", "Work the table above from the top.", "current"),
                   ("Tell customers past a week", "A short note saves a ticket.", "todo")),
        ]}},
]

CUSTOMERS: list[dict[str, Any]] = [
    {"question": "Who are our customers and where is the value?", "spec": {
        "title": "Customer base",
        "summary": "Who the customers are, where they are, and which of them carry the value.",
        "blocks": [
            _kpi("Customers", "customer"),
            _kpi("Lifetime value", "customer", _VALUE, fmt="currency"),
            _scalar("gauge", "Satisfaction", "customer", {"aggregation": "avg", "field": "satisfaction"}, max=5,
                    hint="average score out of 5"),
            _map("Customers by city", "customer", "value", fmt="currency"),
            _chart("pie", "By segment", "customer", ["segment"]),
            _chart("bar", "Value by industry", "customer", ["industry"], [_VALUE], limit=8, fmt="currency"),
            _chart("funnel", "Lifecycle", "customer", ["lifecycle_stage"]),
            _chart("badges", "Countries", "customer", ["country"], limit=12),
            _chart("leaderboard", "Most valuable industries", "customer", ["industry"], [_VALUE], limit=6,
                   fmt="currency"),
            _records("table", "Most valuable", "customer", ["name", "segment", "industry", "lifetime_value"],
                     sort="lifetime_value", limit=8),
        ]}},
]
