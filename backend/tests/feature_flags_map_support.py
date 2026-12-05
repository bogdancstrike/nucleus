"""Shared fixtures and helpers for the feature flags map tests."""

from __future__ import annotations

from src.core.runtime import features


def FLAGGED_ENTRIES():  # noqa: N802 - reads like the constant it stands for
    from src.core.runtime.features.endpoints import _endpoint_entries

    return [entry for entry in _endpoint_entries() if features.owner_of(entry["api_url"])[0]]
