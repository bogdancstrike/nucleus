"""Compiling a condition tree to SQL."""

from __future__ import annotations

from typing import Any

from sqlalchemy import and_, not_, or_

from src.core.http.errors import ValidationError
from src.core.data.query import FieldSet, build_predicate, canonical_operator
from src.core.data.rules.rule_parts import _VALUELESS, _children, _rule_parts

#: A tree deep enough to be a denial-of-service rather than a question.
MAX_DEPTH = 12


MAX_RULES = 200


class _Counter:
    __slots__ = ("rules",)

    def __init__(self) -> None:
        self.rules = 0

    def tick(self) -> None:
        self.rules += 1
        if self.rules > MAX_RULES:
            raise ValidationError(f"a query may contain at most {MAX_RULES} rules")


def compile_tree(tree: dict[str, Any] | None, spec: FieldSet):
    """Compile a builder tree into one SQLAlchemy predicate.

    Returns None for an empty or all-incomplete tree, which callers read as
    "no additional narrowing" rather than "match nothing" — a half-built rule
    in the editor must not blank the results the user is looking at.
    """
    if not tree or not isinstance(tree, dict):
        return None
    return _compile_node(tree, spec, depth=0, counter=_Counter())


def _compile_node(node: dict[str, Any], spec: FieldSet, *, depth: int, counter: _Counter):
    if depth > MAX_DEPTH:
        raise ValidationError(f"query groups may nest at most {MAX_DEPTH} deep")

    kind = (node.get("type") or "group").lower()

    if kind in ("group", "rule_group"):
        properties = node.get("properties") or {}
        # RAQB's current export nests group settings under `properties`; older
        # saved trees and the deterministic seed use top-level keys. Supporting
        # both keeps persisted searches stable across library upgrades.
        conjunction = str(properties.get("conjunction") or node.get("conjunction") or "AND").upper()
        if conjunction not in ("AND", "OR"):
            raise ValidationError("conjunction must be AND or OR")
        parts = [
            compiled
            for child in _children(node)
            if (compiled := _compile_node(child, spec, depth=depth + 1, counter=counter))
            is not None
        ]
        if not parts:
            return None
        combined = and_(*parts) if conjunction == "AND" else or_(*parts)
        return not_(combined) if properties.get("not", node.get("not")) else combined

    if kind in ("rule", "field"):
        counter.tick()
        field, operator, value = _rule_parts(node)
        if not field:
            return None
        field_spec = spec.by_name.get(field)
        if field_spec is None:
            raise ValidationError(
                f"{field!r} is not a searchable field",
                details={"field": field, "available": sorted(spec.by_name)},
            )
        if not field_spec.filterable:
            raise ValidationError(f"{field!r} cannot be filtered")
        canonical = canonical_operator(operator)
        if value in (None, "", []) and canonical not in _VALUELESS:
            # An unfinished rule. Skipping it beats erroring: the editor sends
            # the tree on every keystroke and a half-typed rule is normal.
            return None
        return build_predicate(field_spec, canonical, value)

    raise ValidationError(f"unknown query node type {kind!r}")
