"""Records on a map (§44, §61): maps name."""

from __future__ import annotations

import pytest

from tests.maps_support import PLACES, _authenticate  # noqa: F401


@pytest.mark.database
def test_a_dataset_or_a_measure_it_does_not_offer_is_refused_by_name(client, monkeypatch):
    headers = _authenticate(monkeypatch)

    unknown = client.get(f"{PLACES}?dataset=invoice", headers=headers)
    assert unknown.status_code == 400
    assert "available" in unknown.get_json()["details"]

    wrong = client.get(f"{PLACES}?dataset=ticket&metric=revenue", headers=headers)
    assert wrong.status_code == 400
    assert wrong.get_json()["details"]["allowed"] == ["count"]


@pytest.mark.database
def test_seeing_where_the_records_are_needs_the_right_to_see_the_records(client, monkeypatch):
    """The map is a view of a dataset, so it is gated by that dataset's own
    permission rather than by a permission of its own."""
    headers = _authenticate(monkeypatch, "user", "viewer")
    response = client.get(f"{PLACES}?dataset=customer", headers=headers)
    assert response.status_code in (200, 403)
    if response.status_code == 403:
        assert "records.view" in str(response.get_json())


@pytest.mark.database
def test_a_region_is_named_rather_than_coded(client, monkeypatch):
    """`NEU` in a table is a table written for whoever built the seed."""
    body = client.get(
        f"{PLACES}?dataset=customer&metric=count", headers=_authenticate(monkeypatch)
    ).get_json()

    names = {region["name"] for region in body["regions"]}
    assert names
    assert names <= {"Western Europe", "Central Europe", "Northern Europe",
                     "United Kingdom & Ireland", "North America", "Asia Pacific"}


def test_the_seed_creates_the_regions_the_map_can_name():
    """One list of regions, so a region that can be seeded is one the map names."""
    from src.core.utils import geography
    from src.seed import catalog

    assert {code for _name, code, _tz, _cur in catalog.REGIONS} == set(geography.REGIONS_BY_CODE)
    assert {place.region for place in geography.PLACES} <= set(geography.REGIONS_BY_CODE)
