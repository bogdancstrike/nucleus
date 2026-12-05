"""The pieces of one rule: its children, operator and value."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import ValidationError
from src.core.data.query import canonical_operator


_TEXT_OPERATOR = {
    "eq": "=",
    "ne": "≠",
    "contains": "contains",
    "not": "does not contain",
    "starts": "starts with",
    "ends": "ends with",
    "gt": ">",
    "gte": "≥",
    "lt": "<",
    "lte": "≤",
    "between": "between",
    "before": "before",
    "after": "after",
    "in": "in",
    "not_in": "not in",
    "empty": "is empty",
    "not_empty": "is not empty",
    "exists": "exists",
    "not_exists": "does not exist",
}


_VALUELESS = {"empty", "not_empty", "exists", "not_exists"}


def _children(node: dict[str, Any]) -> list[dict[str, Any]]:
    raw = node.get("children1", node.get("children"))
    if raw is None:
        return []
    if isinstance(raw, dict):
        # Dict order is insertion order in Python 3.7+, and the library builds
        # it in on-screen order, so the inspector text matches the UI top-down.
        return [child for child in raw.values() if isinstance(child, dict)]
    if isinstance(raw, list):
        return [child for child in raw if isinstance(child, dict)]
    raise ValidationError("query group children must be a list or an object")


def _rule_parts(node: dict[str, Any]) -> tuple[str, str, Any]:
    """Field, operator and value of one rule; the field is "" when unchosen.

    A rule whose field has not been picked yet is the first state every rule
    passes through — the editor sends the tree on each change, and the drawer
    is open while it happens. Reporting that as an error would make adding a
    rule fail the request that is showing the results behind it, so it is
    reported as incomplete and skipped, exactly like a rule with no value.
    """
    props = node.get("properties") or {}
    field = props.get("field") or props.get("fieldName") or ""
    operator = props.get("operator") or "eq"
    value = props.get("value")
    if isinstance(value, list):
        # RAQB always wraps values in a list, one entry per operator cardinality
        # (two for `between`). A single-entry list is a scalar to us.
        flat = [v for v in value if v is not None and v != ""]
        if not flat:
            value = None
        elif len(flat) == 1 and canonical_operator(operator) != "between":
            value = flat[0]
        else:
            value = flat
    return str(field), str(operator), value
