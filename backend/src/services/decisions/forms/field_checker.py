"""Checking each field a form declares: type, label, options and limits."""

from __future__ import annotations

import re
from typing import Any

from src.core.http.errors import ValidationError
from src.core.utils.cleaners import string_of
from src.core.utils.value_cleaners import flag_of


FIELD_TYPES = ("text", "textarea", "email", "number", "select", "multiselect", "date", "file",
               "rating", "heading")


HONEYPOT = "website"


def _refuse(message: str) -> ValidationError:
    return ValidationError(message, details={"field": "fields"})


class _FieldChecker:
    """Checks a form's fields in order, remembering ids and mapped columns so
    far: an id must be unique, a column written once, and a condition may only
    look at a field above it."""

    def __init__(self, writable) -> None:
        self.writable = writable
        self.seen_ids: set[str] = set()
        self.mapped: set[str] = set()

    def check(self, index: int, item: Any) -> dict[str, Any]:
        if not isinstance(item, dict):
            raise _refuse(f"Field {index + 1} is not an object.")
        kind = string_of(item.get("type"), field="type")
        if kind not in FIELD_TYPES:
            raise _refuse(f"Field {index + 1}: unknown type {kind!r}.")
        ident = string_of(item.get("id"), field="id") or f"f{index + 1}"
        if not re.match(r"^[A-Za-z0-9_-]{1,40}$", ident) or ident in self.seen_ids or ident == HONEYPOT:
            raise _refuse(f"Field {index + 1}: the id must be unique and simple.")
        self.seen_ids.add(ident)
        label = string_of(item.get("label"), field="label").strip()
        if not label:
            raise _refuse(f"Field {index + 1} needs a label.")
        field: dict[str, Any] = {"id": ident, "type": kind, "label": label[:200],
                                 "help": string_of(item.get("help"), field="help")[:400],
                                 "required": flag_of(item.get("required"), field="required") and kind != "heading",
                                 "placeholder": string_of(item.get("placeholder"), field="placeholder")[:120]}
        if kind in ("select", "multiselect"):
            options = [str(option).strip()[:120] for option in item.get("options") or [] if str(option).strip()]
            if not options:
                raise _refuse(f"{label}: give at least one option.")
            field["options"] = options
        if kind == "rating":
            field["max"] = min(10, max(3, int(item.get("max") or 5)))
        self._mapping(field, item, kind, label)
        self._visibility(field, item, ident, label)
        return field

    def _mapping(self, field: dict[str, Any], item: dict[str, Any], kind: str, label: str) -> None:
        map_to = string_of(item.get("map_to"), field="map_to")
        if not map_to or kind in ("heading", "file"):
            return
        if map_to not in self.writable:
            raise _refuse(f"{label}: {map_to!r} is not a field the dataset accepts.")
        if map_to in self.mapped:
            raise _refuse(f"Two fields write {map_to!r}.")
        self.mapped.add(map_to)
        field["map_to"] = map_to

    def _visibility(self, field: dict[str, Any], item: dict[str, Any], ident: str, label: str) -> None:
        visible = item.get("visible_when")
        if not (isinstance(visible, dict) and visible.get("field")):
            return
        if str(visible["field"]) not in self.seen_ids - {ident}:
            raise _refuse(f"{label}: it can only depend on a field above it.")
        field["visible_when"] = {"field": str(visible["field"]), "equals": visible.get("equals")}
