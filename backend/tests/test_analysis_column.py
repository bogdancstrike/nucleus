"""Grouped analysis (§2, §28, §44, §71): analysis column."""

from __future__ import annotations

import pytest

from tests.analysis_support import RUN, _authenticate  # noqa: F401


@pytest.mark.database
def test_a_filter_applies_to_the_analysis_and_not_only_to_the_list(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    everything = client.post(
        RUN, json={"resource_type": "ticket"}, headers=headers
    ).get_json()
    critical = client.post(
        RUN, json={"resource_type": "ticket", "filters": {"severity": "CRITICAL"}},
        headers=headers,
    ).get_json()

    assert 0 < critical["matched"] < everything["matched"]


@pytest.mark.database
def test_a_column_the_declaration_does_not_publish_cannot_be_grouped_by(client, monkeypatch):
    response = client.post(
        RUN,
        json={"resource_type": "order", "dimensions": ["customer_id"]},
        headers=_authenticate(monkeypatch),
    )

    # A UUID groups into one row per record, which is a list rather than an
    # analysis — and the refusal names what can be grouped by instead.
    assert response.status_code == 400
    assert "status" in response.get_json()["details"]["available"]


@pytest.mark.database
def test_a_text_column_cannot_be_summed(client, monkeypatch):
    response = client.post(
        RUN,
        json={"resource_type": "order", "measures": [{"aggregation": "sum", "field": "reference"}]},
        headers=_authenticate(monkeypatch),
    )

    assert response.status_code == 400
    assert "total" in response.get_json()["details"]["available"]


@pytest.mark.database
def test_three_dimensions_are_refused_because_no_chart_draws_them(client, monkeypatch):
    response = client.post(
        RUN,
        json={"resource_type": "ticket", "dimensions": ["status", "severity", "channel"]},
        headers=_authenticate(monkeypatch),
    )

    assert response.status_code == 400


@pytest.mark.database
def test_the_description_names_the_query_that_ran(client, monkeypatch):
    body = client.post(
        RUN,
        json={
            "resource_type": "customer",
            "dimensions": ["segment"],
            "measures": [{"aggregation": "sum", "field": "lifetime_value"}],
            "period": "last_90_days",
        },
        headers=_authenticate(monkeypatch),
    ).get_json()

    # Written from the same objects the SQL was built from, so a panel heading
    # cannot describe a different query than the one that ran (§51).
    assert "lifetime value" in body["description"]
    assert "segment" in body["description"]
    assert "90" in body["description"]


@pytest.mark.database
def test_an_average_has_no_remainder_because_averages_do_not_decompose(client, monkeypatch):
    body = client.post(
        RUN,
        json={
            "resource_type": "customer",
            "dimensions": ["country"],
            "measures": [{"aggregation": "avg", "field": "satisfaction"}],
            "limit": 3,
        },
        headers=_authenticate(monkeypatch),
    ).get_json()

    assert body["truncated"] is True
    # A "remaining average" obtained by subtraction is a number that looks
    # right and is not, so it is reported as absent instead.
    assert body["other"]["values"]["avg:satisfaction"] is None


@pytest.mark.database
def test_analysis_requires_the_permission_the_dataset_declares(client, monkeypatch):
    _authenticate(monkeypatch, "user", "viewer")
    monkeypatch.setattr("src.core.auth.users.permissions_for", lambda *_args: set())

    response = client.post(
        RUN, json={"resource_type": "order"},
        headers={"Authorization": "Bearer verified-but-unprivileged"},
    )

    assert response.status_code == 403
    assert response.get_json()["details"]["missing"] == ["records.view"]
