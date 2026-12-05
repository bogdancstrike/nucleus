"""Loading a spreadsheet somebody exported from something else (§29): imports discarding."""

from __future__ import annotations

from src.services.transfer import imports as service
from tests.imports_support import (  # noqa: F401
    _authenticate,
    _begin,
    _csv,
    _discard,
    _rows,
    pytestmark,
)
from tests.patching import patch_package


def test_a_discarded_import_frees_its_slot(client, monkeypatch):
    patch_package(monkeypatch, service, "MAX_OPEN_PER_PERSON", 1)
    headers = _authenticate(monkeypatch)
    first = _begin(client, headers, _csv(_rows(1))).get_json()
    _discard(client, headers, first["id"])

    second = _begin(client, headers, _csv(_rows(1)))
    assert second.status_code == 201
    _discard(client, headers, second.get_json()["id"])
