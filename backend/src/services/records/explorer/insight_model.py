"""The insight a dataset declares: its metrics, and how an insight is drawn from them."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Metric:
    """One headline number a dataset can answer about itself.

    Declared beside the fields rather than computed in a page, for the same
    reason the field catalogue is: a number a screen works out for itself is a
    second definition of it, and the two disagree the first time somebody
    changes what "open" means.
    """

    key: str
    label: str
    #: `count` · `sum` · `avg` · `share` — `share` is the percentage of rows
    #: matching `equals`, which is how "SLA breached" and "overdue" are asked.
    kind: str = "count"
    #: The field aggregated. Required for `sum` and `avg`.
    field: str = ""
    #: For `count` and `share`: restrict to rows whose `field` is one of these.
    equals: tuple[str, ...] = ()
    #: How the client should render it: `number` · `currency` · `percent` ·
    #: `hours`. A formatting hint, not a unit conversion.
    format: str = "number"
    hint: str = ""


@dataclass(frozen=True, slots=True)
class Insight:
    """What a dataset can say about the rows currently in view.

    Three shapes, because three questions are worth answering above a list:
    *how much* (metrics), *of what kinds* (breakdowns) and *going which way*
    (a trend). Anything more specific belongs on a report.
    """

    metrics: tuple[Metric, ...] = ()
    #: Faceted fields worth charting rather than only filtering by.
    breakdowns: tuple[str, ...] = ()
    #: The date field a time series is drawn over, when one makes sense.
    trend: str = ""
    #: Aggregated alongside the trend, when the dataset has money or effort in
    #: it. Empty means the trend counts rows.
    trend_value: str = ""
