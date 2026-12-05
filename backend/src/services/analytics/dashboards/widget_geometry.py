"""A widget's place on the grid: position, size and the bounds it must stay within."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import ValidationError
from src.models.personal import DashboardWidget
from src.services.analytics.dashboards.widget_sizes import DEFAULT_SIZES, MAX_HEIGHT, MIN_HEIGHT


def _geometry(
    payload: dict[str, Any],
    *,
    columns: int,
    existing: DashboardWidget | None = None,
    partial: bool = True,
    kind: str = "",
) -> dict[str, Any]:
    """Where the card sits, checked so a grid cannot render on top of itself.

    A size the caller did not give comes from the *kind*, which is the one
    place that knows a KPI wants three columns and a heatmap wants six. A
    client that had to send sizes would be a second copy of that table.
    """
    out: dict[str, Any] = {}
    default_width, default_height = DEFAULT_SIZES.get(kind, (4, 2))

    def number(key: str, default: int) -> int:
        if key in payload:
            try:
                return int(payload[key])
            except (TypeError, ValueError) as exc:
                raise ValidationError(f"{key} must be a whole number.") from exc
        if existing is not None:
            return int(getattr(existing, key))
        return default

    width = number("width", default_width)
    height = number("height", default_height)
    x = number("x", 0)
    y = number("y", 0)

    if not 1 <= width <= columns:
        raise ValidationError(
            f"A widget is between 1 and {columns} columns wide.",
            details={"width": width, "columns": columns},
        )
    if not MIN_HEIGHT <= height <= MAX_HEIGHT:
        raise ValidationError(
            f"A widget is between {MIN_HEIGHT} and {MAX_HEIGHT} rows tall.",
            details={"height": height},
        )
    if x < 0 or y < 0:
        raise ValidationError("A widget sits at a non-negative position.")
    if x + width > columns:
        # Refused rather than clamped: a card silently narrowed on save is a
        # layout the reader did not choose and cannot undo.
        raise ValidationError(
            "That widget would hang off the right of the grid.",
            details={"x": x, "width": width, "columns": columns},
        )

    if not partial or any(key in payload for key in ("x", "y", "width", "height")):
        out.update({"x": x, "y": y, "width": width, "height": height})
    return out
