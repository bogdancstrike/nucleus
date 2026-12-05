"""The suggested insights per dataset (data) — the templates on /ai/insights.

Keys are `<dataset>-<n>` in this order (`lookup.find`), and the seed saves
some by key, so a template is appended rather than inserted.
"""

from __future__ import annotations

from typing import Any

from src.services.analytics.insights.suggestions.everything import EVERYTHING
from src.services.analytics.insights.suggestions.sales import CUSTOMERS, ORDERS
from src.services.analytics.insights.suggestions.work import DEVICES, PROJECTS, TASKS, TICKETS

SUGGESTIONS: dict[str, list[dict[str, Any]]] = {
    "order": [*ORDERS, EVERYTHING],
    "ticket": TICKETS,
    "project": PROJECTS,
    "customer": CUSTOMERS,
    "task": TASKS,
    "device": DEVICES,
}
