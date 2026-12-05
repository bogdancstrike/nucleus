"""Small pure-ish helpers whose failure modes the HTTP tests never reach: core units samples."""

from __future__ import annotations

import pytest


@pytest.mark.database
def test_every_dataset_profiles_and_samples(client, monkeypatch):
    """Profiled directly, past the cache — a warm Redis would otherwise skip it."""
    from src.core.data.db import session_scope
    from src.core.http.errors import ValidationError
    from src.services.records import catalog
    from src.services.records.explorer import resources

    class Everyone:
        def can(self, *_):
            return True

        def require(self, *_):
            return None

    with session_scope() as session:
        everything = catalog.catalogue(session, principal=Everyone(), refresh=True)
        assert everything["total"] == len(resources())
        assert everything["field_count"] > 0
        for item in everything["items"]:
            assert all(0 <= field["completeness"] <= 100 for field in item["fields"])

        key = next(iter(resources()))
        profiled = catalog._profile(session, resources()[key])
        assert profiled["key"] == key
        with pytest.raises(ValidationError):
            catalog.dataset(session, "no-such-dataset", principal=Everyone())
        with pytest.raises(ValidationError):
            catalog.sample(session, "no-such-dataset", principal=Everyone(), field="x")
        with pytest.raises(ValidationError):
            catalog.sample(session, key, principal=Everyone(), field="no-such-field")
        field = resources()[key].fields.fields[0].name
        sampled = catalog.sample(session, key, principal=Everyone(), field=field)
        assert sampled["resource_type"] == key
