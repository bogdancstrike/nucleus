"""Shared fixtures and helpers for the storage tests."""

from __future__ import annotations

import pytest

from src.core.files import storage


@pytest.fixture()
def local(tmp_path):
    return storage.LocalStorage(str(tmp_path), secret="test-secret", prefix="/platform")
