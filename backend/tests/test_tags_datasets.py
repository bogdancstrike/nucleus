"""Tags: tags datasets."""

from __future__ import annotations

import pytest

from tests.tags_support import TAGS, _authenticate  # noqa: F401


@pytest.mark.database
def test_every_entity_dataset_can_carry_tags(client, monkeypatch):
    """Orders were the one dataset that could not, for no reason at all.

    The other five tables had a `tags` column and this one did not, so a shared
    vocabulary stopped at the ledger — an asymmetry nothing would have
    reported.
    """
    from src.services.records.explorer import resources

    headers = _authenticate(monkeypatch)
    taggable = set(client.get(TAGS, headers=headers).get_json()["taggable"])
    assert taggable == set(resources())
    for resource in resources().values():
        assert hasattr(resource.model, "tags"), resource.key
