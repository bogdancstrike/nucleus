"""Data Explorer HTTP contract: auth, SQL queries and saved visibility: explorer global search catalogue."""

from __future__ import annotations

import pytest

from tests.explorer_support import PREFIX, _authenticate  # noqa: F401


@pytest.mark.database
def test_completeness_is_measured_against_the_whole_dataset(client, monkeypatch):
    response = client.get(f"{PREFIX}/api/catalog/datasets", headers=_authenticate(monkeypatch))

    tasks = next(item for item in response.get_json()["items"] if item["key"] == "task")
    assert tasks["record_count"] > 0
    reference = next(field for field in tasks["fields"] if field["name"] == "reference")
    description = next(field for field in tasks["fields"] if field["name"] == "description")

    # A required column is complete; an optional one is not, and the count it
    # was derived from is returned beside the percentage.
    assert reference["completeness"] == 100.0
    assert reference["filled"] == tasks["record_count"]
    assert 0 < description["completeness"] < 100
    assert description["filled"] < tasks["record_count"]


@pytest.mark.database
def test_the_catalogue_reports_the_values_a_field_actually_holds(client, monkeypatch):
    """The declared choices are what the code allows; this is what the data has."""
    response = client.get(
        f"{PREFIX}/api/catalog/datasets/task?field=status", headers=_authenticate(monkeypatch)
    )

    body = response.get_json()
    assert body["field"] == "status"
    counts = [entry["count"] for entry in body["values"]]
    assert counts == sorted(counts, reverse=True)
    from src.core import vocabulary

    assert {entry["value"] for entry in body["values"]} <= set(vocabulary.TASK_STATUS)


@pytest.mark.database
def test_the_catalogue_refuses_an_unknown_dataset_or_field(client, monkeypatch):
    headers = _authenticate(monkeypatch)

    dataset = client.get(f"{PREFIX}/api/catalog/datasets/secrets", headers=headers)
    field = client.get(f"{PREFIX}/api/catalog/datasets/task?field=nope", headers=headers)

    assert dataset.status_code == 400
    assert "task" in dataset.get_json()["details"]["available"]
    assert field.status_code == 400
    assert "status" in field.get_json()["details"]["available"]


def test_the_catalogue_requires_a_token(client):
    assert client.get(f"{PREFIX}/api/catalog/datasets").status_code == 401


@pytest.mark.database
def test_facets_are_computed_only_when_they_are_asked_for(client, monkeypatch):
    """A GROUP BY per faceted column is work somebody waits for, and the
    explorer filters through the condition builder rather than a facet row."""
    headers = _authenticate(monkeypatch)
    body = {"resource_type": "task", "columns": ["reference"], "page_size": 5}

    default = client.post(f"{PREFIX}/api/explorer/query", headers=headers, json=body)
    asked = client.post(
        f"{PREFIX}/api/explorer/query", headers=headers, json={**body, "facets": True}
    )

    assert default.get_json()["facets"] == {}
    facets = asked.get_json()["facets"]
    assert set(facets) == {"status", "priority", "kind"}
    assert facets["status"], "a faceted column with rows must offer values"
