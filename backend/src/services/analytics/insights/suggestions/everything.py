""""Show me everything": one page that uses every component, over orders.

It is the registry's living sample — every kind drawn over real data that
fits it — so a new component is added here as well as to the vocabulary, and
`test_insight_components` checks that none is missing.
"""

from __future__ import annotations

from typing import Any

from src.services.analytics.insights.suggestions.builders import _chart, _kpi, _records

_REVENUE = {"aggregation": "sum", "field": "total"}
_MONTH = {"field": "placed_at", "granularity": "month"}
_YEAR = "last_365_days"


def _scalar(kind: str, label: str, **props: Any) -> dict[str, Any]:
    return {"type": kind, "label": label, "width": "third", "format": "currency",
            "query": {"dataset": "order", "measures": [_REVENUE], "period": "last_90_days"}, **props}


EVERYTHING: dict[str, Any] = {
    "question": "Show me everything",
    "spec": {
        "title": "Orders, every way at once",
        "summary": "Every component the insight registry knows, each drawn over the orders it fits.",
        "blocks": [
            _kpi("Orders · 90 days", "order", period="last_90_days", compare=True),
            _scalar("gauge", "Revenue against 2M", max=2_000_000),
            _scalar("bullet", "Revenue against target", target=1_500_000, max=2_000_000),
            {**_chart("sparkline", "", "order", [_MONTH], [_REVENUE], period=_YEAR, width="third", fmt="currency"),
             "label": "Revenue trend"},
            _scalar("progress", "Towards 2M", max=2_000_000),
            {**_chart("stat_group", "Orders by channel", "order", ["channel"], period=_YEAR, width="full")},
            _chart("area", "Revenue by month", "order", [_MONTH], [_REVENUE], period=_YEAR, width="full", fmt="currency"),
            _chart("line", "Orders by month", "order", [_MONTH], period=_YEAR),
            _chart("bar", "Orders by status and channel", "order", ["status", "channel"], period=_YEAR),
            _chart("pie", "Orders by channel", "order", ["channel"], period=_YEAR),
            _chart("donut", "Orders by payment", "order", ["payment_status"], period=_YEAR),
            _chart("funnel", "Orders by status", "order", ["status"], period=_YEAR),
            _chart("treemap", "Revenue by channel", "order", ["channel"], [_REVENUE], period=_YEAR, fmt="currency"),
            _chart("radar", "Channels, three ways", "order", ["channel"],
                   ["count", _REVENUE, {"aggregation": "avg", "field": "total"}], period=_YEAR),
            _chart("waterfall", "Revenue, channel by channel", "order", ["channel"], [_REVENUE], period=_YEAR,
                   fmt="currency"),
            _chart("scatter", "Orders against revenue, per channel", "order", ["channel"], ["count", _REVENUE],
                   period=_YEAR),
            _chart("heatmap", "Status by channel", "order", ["channel", "status"], period=_YEAR, width="full"),
            _chart("sankey", "From channel to status", "order", ["channel", "status"], period=_YEAR, width="full"),
            _chart("calendar", "Orders per day", "order", [{"field": "placed_at", "granularity": "day"}],
                   period=_YEAR, width="full"),
            _chart("comparison", "Revenue by channel", "order", ["channel"], [_REVENUE], period=_YEAR, fmt="currency"),
            _chart("leaderboard", "Busiest statuses", "order", ["status"], period=_YEAR),
            _chart("status_grid", "Orders by status", "order", ["status"], period=_YEAR),
            _chart("badges", "Payment states", "order", ["payment_status"], period=_YEAR),
            _chart("key_value", "Average order by channel", "order", ["channel"],
                   [{"aggregation": "avg", "field": "total"}], period=_YEAR, fmt="currency"),
            {"type": "map", "title": "Revenue by city", "places": {"dataset": "order", "metric": "revenue"},
             "width": "full", "format": "currency"},
            {"type": "divider", "title": "The records behind it"},
            _chart("table", "Revenue by channel", "order", ["channel"], ["count", _REVENUE], period=_YEAR,
                   width="full"),
            _records("list", "Latest orders", "order", ["reference", "status", "total"], sort="placed_at",
                     width="half"),
            _records("timeline", "Recent orders", "order", ["reference", "status", "placed_at"], sort="placed_at",
                     width="half"),
            {"type": "quote", "text": "Every component here is drawn from the same validated, permission-checked spec."},
            {"type": "callout", "tone": "info", "title": "How to read this",
             "text": "Each block is one component of the registry; ask a narrower question for a focused page."},
            {"type": "steps", "title": "What to do next", "items": [
                {"title": "Ask a question", "text": "Describe what you want to know.", "status": "done"},
                {"title": "Refine", "text": "Add to the page or change a chart.", "status": "current"},
                {"title": "Save and share", "text": "Pin it to a dashboard.", "status": "todo"}]},
            {"type": "markdown", "text": "**Tip:** any of these can be saved to a dashboard."},
        ],
    },
}
