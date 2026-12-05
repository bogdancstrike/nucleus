"""Redis caches the expensive aggregates, and the writes invalidate them: cache generations."""

from __future__ import annotations

import pytest

from src.core.data import cache
from tests.cache_support import (  # noqa: F401
    PREFIX,
    _authenticate,
    clean_generations,
)


def test_generations_of_nothing_is_nothing():
    assert cache.generations() == {}


@pytest.mark.cache
@pytest.mark.database
def test_a_write_shows_up_in_the_dashboard_immediately(client, monkeypatch):
    """The number somebody just changed is the number they are checking.

    This is the whole argument for invalidating on writes rather than on a
    timer, and it is asserted end to end: read the overview, create a ticket,
    read it again. Behind a TTL the second read would be the first one's
    answer, and the reader would be told their own change had not happened.
    """
    headers = _authenticate(monkeypatch)
    # `/dashboard/summary` is in the bare namespace, not under `/api`.
    url = f"{PREFIX}/dashboard/summary?period=last_30_days"

    def open_tickets() -> float:
        response = client.get(url, headers=headers)
        assert response.status_code == 200, response.get_data(as_text=True)
        body = response.get_json()
        tile = next(kpi for kpi in body["kpis"] if kpi["key"] == "open_tickets")
        return float(tile["value"])

    before = open_tickets()
    # Cached now — the second read must be the same number, or there is nothing
    # to invalidate and this test proves nothing.
    assert open_tickets() == before

    created = client.post(
        f"{PREFIX}/api/records/ticket",
        json={
            "subject": "Cache invalidation probe",
            "description": "Created by the cache test.",
            "status": "OPEN",
            "priority": "NORMAL",
            "severity": "MINOR",
            "category": "SUPPORT",
            "channel": "EMAIL",
        },
        headers=headers,
    )
    assert created.status_code == 201, created.get_json()
    ticket_id = created.get_json()["id"]

    try:
        assert open_tickets() == before + 1
    finally:
        client.delete(f"{PREFIX}/api/records/ticket/{ticket_id}", headers=headers)

    # And the delete invalidates it too, which is the same mechanism and worth
    # asserting because a delete is the write most often forgotten.
    assert open_tickets() == before


@pytest.mark.cache
@pytest.mark.database
def test_a_dataset_summary_is_the_same_for_every_reader_who_may_see_it(client, monkeypatch):
    """Why the insights cache key carries no principal.

    The aggregate is not keyed on who is asking, on the grounds that
    `_base_statement` narrows by soft-deletion and nothing else. That is a
    claim about the query, so it is asserted: two personas, both holding
    `records.view`, get the same total. If a resource is ever scoped by
    organization or assignment, this fails — and the scope has to enter the
    cache key before it can pass again.
    """
    body = {"resource_type": "ticket", "columns": ["reference", "status"], "page_size": 5}

    _authenticate(monkeypatch, "admin", "administrator")
    as_admin = client.post(
        f"{PREFIX}/api/explorer/insights", json=body,
        headers={"Authorization": "Bearer cache-admin"},
    ).get_json()

    _authenticate(monkeypatch, "analyst", "analyst")
    as_analyst = client.post(
        f"{PREFIX}/api/explorer/insights", json=body,
        headers={"Authorization": "Bearer cache-analyst"},
    ).get_json()

    assert as_admin["total"] == as_analyst["total"]
    assert [metric["value"] for metric in as_admin["metrics"]] == [
        metric["value"] for metric in as_analyst["metrics"]
    ]


@pytest.mark.cache
@pytest.mark.database
def test_a_bad_query_is_a_bad_request_rather_than_a_cache_key(client, monkeypatch):
    # Validated before anything is cached: a payload naming a field that does
    # not exist has to fail, and a cache that answered it would fail *once* and
    # then succeed with nothing in it.
    headers = _authenticate(monkeypatch)
    refused = client.post(
        f"{PREFIX}/api/explorer/insights",
        json={"resource_type": "nonesuch"},
        headers=headers,
    )
    assert refused.status_code in (400, 404)
