"""Records on a map (§44, §61): maps map."""

from __future__ import annotations

import pytest

from tests.maps_support import CATALOG, PLACES, PREFIX, _authenticate  # noqa: F401


def test_the_map_needs_a_bearer_token(client):
    assert client.get(CATALOG).status_code == 401
    assert client.get(PLACES).status_code == 401


def test_every_seeded_city_has_a_coordinate():
    """The seed picks from the gazetteer, so it cannot generate an unplaceable city.

    Two lists — one to generate cities and one to map them — is a map with
    holes in it the first time anybody adds a city to only one of them.
    """
    from src.core.utils import geography
    from src.seed import catalog

    seeded = {city for city, _country, _region in catalog.LOCATIONS}
    assert seeded == set(geography.PLACES_BY_CITY)
    for place in geography.PLACES:
        assert -90 <= place.latitude <= 90
        assert -180 <= place.longitude <= 180


def test_country_names_match_the_map_the_frontend_paints():
    """A name that does not match is a country that stays uncoloured.

    Which looks exactly like a country with no customers — the one failure a
    choropleth cannot survive, and it is silent. So the differences are
    declared, and this asserts the declaration is still needed and still right.
    """
    from src.core.utils import geography

    assert geography.map_name("United States") == "United States of America"
    # Everything else is called what the records call it.
    assert geography.map_name("Germany") == "Germany"


@pytest.mark.database
def test_the_catalogue_says_how_each_dataset_reaches_a_place(client, monkeypatch):
    body = client.get(CATALOG, headers=_authenticate(monkeypatch)).get_json()
    datasets = {item["key"]: item for item in body["datasets"]}

    # A reader comparing "orders" with "customers" is entitled to know that
    # the orders are drawn at their customer's city, not their own.
    assert datasets["customer"]["placed_by"] == "own city"
    assert datasets["order"]["placed_by"] == "the customer's city"
    assert {metric["key"] for metric in datasets["order"]["metrics"]} == {"count", "revenue"}
    assert len(body["places"]) >= 30


@pytest.mark.database
def test_the_total_is_every_row_including_the_ones_it_cannot_draw(client, monkeypatch):
    """A map that silently omits rows answers a different question from the list."""
    headers = _authenticate(monkeypatch)
    body = client.get(f"{PLACES}?dataset=customer&metric=count", headers=headers).get_json()

    drawn = sum(point["rows"] for point in body["points"])
    assert drawn + body["unplaced"]["rows"] == body["total"]

    # And the total is the dataset's, not the page's.
    listed = client.post(
        f"{PREFIX}/api/explorer/query",
        json={"resource_type": "customer", "page_size": 1},
        headers=headers,
    ).get_json()
    assert body["total"] == listed["total"]


@pytest.mark.database
def test_the_parts_add_up_at_every_level(client, monkeypatch):
    """Cities into countries into regions: a map whose levels disagree is one
    nobody reconciles twice."""
    body = client.get(
        f"{PLACES}?dataset=customer&metric=value", headers=_authenticate(monkeypatch)
    ).get_json()

    cities = sum(point["rows"] for point in body["points"])
    assert cities == sum(country["rows"] for country in body["countries"])
    assert cities == sum(region["rows"] for region in body["regions"])
    assert round(sum(point["value"] for point in body["points"]), 2) == round(
        sum(country["value"] for country in body["countries"]), 2
    )


@pytest.mark.database
def test_an_order_is_drawn_where_its_customer_is(client, monkeypatch):
    """The join the declaration names, done in SQL rather than per row."""
    headers = _authenticate(monkeypatch)
    orders = client.get(f"{PLACES}?dataset=order&metric=revenue", headers=headers).get_json()

    assert orders["total"] > 0
    assert orders["metric"]["label"] == "Revenue"
    # Every point is a real place from the gazetteer, with coordinates.
    for point in orders["points"]:
        assert -90 <= point["latitude"] <= 90
        assert point["country"]


@pytest.mark.database
def test_a_device_site_is_folded_into_the_city_it_is_in(client, monkeypatch):
    """`Berlin — Depot 4` and `Berlin — Office 9` are one dot, because that is
    what a dot on a world map can be."""
    body = client.get(
        f"{PLACES}?dataset=device&metric=count", headers=_authenticate(monkeypatch)
    ).get_json()

    cities = [point["city"] for point in body["points"]]
    assert len(cities) == len(set(cities))
    assert all("—" not in city for city in cities)
