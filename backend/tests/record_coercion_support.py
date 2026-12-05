"""Shared fixtures and helpers for the record coercion tests."""

from __future__ import annotations

from types import SimpleNamespace


def _field(kind: str, *, name: str = "f", title: str = "Field", choices=(), column=None):
    return SimpleNamespace(kind=kind, name=name, title=title, choices=choices, column=column)


def _spec(minimum=None, maximum=None, required=False):
    return SimpleNamespace(minimum=minimum, maximum=maximum, required=required)
