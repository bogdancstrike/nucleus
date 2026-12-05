"""The insight spec vocabulary and limits."""

from __future__ import annotations

SPEC_VERSION = 1


#: Every component an insight may use, with the props each one reads. Thirty-four
#: of them, in five families that share how their data is bound (see
#: `binding.py`): charts take categories × series, scalars take one total,
#: rankings take labelled items, and the rest carry their own text.
REGISTRY: dict[str, dict[str, str]] = {
    # Scalars: one number from a query with no dimensions.
    "kpi": {"label": "text", "value": "scalar", "format": "format", "hint": "text", "compare": "bool"},
    "progress": {"label": "text", "value": "scalar", "max": "scalar", "format": "format", "hint": "text"},
    "gauge": {"label": "text", "value": "scalar", "max": "scalar", "format": "format", "hint": "text"},
    "bullet": {"label": "text", "value": "scalar", "target": "scalar", "max": "scalar", "format": "format",
               "hint": "text"},
    # Charts: categories from the first dimension, series from the measures
    # (or from the second dimension).
    "bar": {"title": "text", "stacked": "bool", "horizontal": "bool", "format": "format"},
    "line": {"title": "text", "format": "format"},
    "area": {"title": "text", "stacked": "bool", "format": "format"},
    "pie": {"title": "text", "format": "format"},
    "donut": {"title": "text", "format": "format"},
    "funnel": {"title": "text", "format": "format"},
    "treemap": {"title": "text", "format": "format"},
    "radar": {"title": "text", "format": "format"},
    "heatmap": {"title": "text", "format": "format"},
    "scatter": {"title": "text", "format": "format"},
    "waterfall": {"title": "text", "format": "format"},
    "sankey": {"title": "text", "format": "format"},
    "calendar": {"title": "text", "format": "format"},
    "sparkline": {"label": "text", "format": "format", "hint": "text"},
    # Rankings: labelled items, each with a value.
    "table": {"title": "text"},
    "list": {"title": "text"},
    "comparison": {"title": "text", "format": "format"},
    "leaderboard": {"title": "text", "format": "format"},
    "stat_group": {"title": "text", "format": "format"},
    "status_grid": {"title": "text", "format": "format"},
    "badges": {"title": "text"},
    "key_value": {"title": "text", "format": "format"},
    "timeline": {"title": "text"},
    # Places: records folded by city (or places the spec names), as pins.
    "map": {"title": "text", "format": "format"},
    # Narrative: the spec carries its own content.
    "markdown": {"text": "long"},
    "callout": {"tone": "tone", "title": "text", "text": "long"},
    "steps": {"title": "text"},
    "quote": {"text": "long", "title": "text"},
    "divider": {"title": "text"},
    "section": {"title": "text"},
}


#: Drawn from categories × series.
CHARTS = frozenset({"bar", "line", "area", "pie", "donut", "funnel", "treemap", "radar", "heatmap", "scatter",
                    "waterfall", "sankey", "calendar", "sparkline"})


#: Drawn from one total.
SCALARS = frozenset({"kpi", "progress", "gauge", "bullet"})


#: Drawn from labelled items (`{title, value}`), grouped from a query's rows.
RANKINGS = frozenset({"list", "leaderboard", "stat_group", "status_grid", "badges", "key_value"})


#: Nodes whose data comes from a query rather than from the spec itself.
QUERIED = frozenset({"table", "comparison", "timeline"} | CHARTS | SCALARS | RANKINGS)


#: Drawn from places — records folded by city, or points the spec names.
PLACED = frozenset({"map"})


#: Nodes a model may fill in by hand, because they are prose or a short list.
INLINE = frozenset({"comparison", "timeline", "steps"} | RANKINGS)


WIDTHS = ("full", "half", "third")


FORMATS = ("number", "currency", "percent", "duration", "text")


TONES = ("info", "success", "warning", "danger")


MAX_NODES = 40


MAX_DEPTH = 2


MAX_TEXT = 200


MAX_LONG = 4000


MAX_ROWS = 20


MAX_INLINE_ITEMS = 50


class SpecError(Exception):
    """A spec that cannot be used at all (not a dict, no blocks)."""
