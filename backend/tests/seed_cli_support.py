"""Shared fixtures and helpers for the seed cli tests."""

from __future__ import annotations

import pytest

from tests.patching import patch_package


SYNC_FLAGS = (
    "--sync-files",
    "--sync-exports",
    "--sync-imports",
    "--sync-favorites",
    "--sync-tags",
    "--sync-searches",
    "--sync-sessions",
    "--sync-roles",
    "--sync-settings",
    "--sync-mailboxes",
    "--sync-org",
    "--sync-flags",
    "--sync-activity",
    "--sync-preferences",
    "--sync-health",
    "--sync-jobs",
    "--sync-automations",
    "--sync-reports",
    # The feature repairs added with each workstream (§18, §41–49, §12–25).
    "--sync-analytics",
    "--sync-workflows",
    "--sync-developers",
    "--sync-planning",
    "--sync-approvals",
    "--sync-time",
    "--sync-sla",
    "--sync-forms",
    "--sync-dashboards",
    "--sync-insights",
    "--sync-knowledge",
    "--sync-assistant",
    "--sync-collab",
    "--sync-onboarding",
    "--sync-report-documents",
)


@pytest.fixture()
def local_storage(monkeypatch, tmp_path):
    from src.core.files import storage
    from src.core.files.storage import LocalStorage

    store = LocalStorage(str(tmp_path / "objects"), secret="test", prefix="/files")
    patch_package(monkeypatch, storage, "for_config", lambda **_kwargs: store)
    return store
