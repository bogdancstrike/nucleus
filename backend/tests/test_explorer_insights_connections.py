"""Data Explorer HTTP contract: auth, SQL queries and saved visibility: explorer insights connections."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from tests.explorer_support import PREFIX, _authenticate  # noqa: F401


@pytest.mark.database
def test_the_connection_map_answers_before_a_record_is_chosen(client, monkeypatch):
    """The landing view of §50: how does any of this connect, in aggregate."""
    response = client.get(
        f"{PREFIX}/api/relationships/overview", headers=_authenticate(monkeypatch)
    )

    assert response.status_code == 200
    body = response.get_json()

    keys = {node["key"] for node in body["nodes"]}
    assert {"ticket", "customer", "order", "project"} <= keys
    assert all(node["count"] > 0 for node in body["nodes"])

    # Every edge is a foreign key that exists, in the direction it points.
    edge = next(
        item for item in body["edges"]
        if item["source"] == "order" and item["target"] == "customer"
    )
    assert edge["relation"] == "customer_id"
    assert edge["count"] > 0
    assert 0 < edge["coverage"] <= 100
    # Edges are ordered by weight, so the map's strongest links are first.
    counts = [item["count"] for item in body["edges"]]
    assert counts == sorted(counts, reverse=True)

    # Hubs are the records the most rows point at — the useful place to start.
    assert body["hubs"]
    assert all(hub["connections"] > 0 for hub in body["hubs"])
    assert body["totals"]["relations"] == len(body["edges"])


@pytest.mark.database
def test_the_connection_map_omits_datasets_the_caller_cannot_read(client, monkeypatch):
    # The map is drawn from what the reader may see, not from the schema —
    # otherwise it is a diagram of data they were refused.
    _authenticate(monkeypatch, "user", "viewer")
    monkeypatch.setattr("src.core.auth.users.permissions_for", lambda *_args: set())

    response = client.get(
        f"{PREFIX}/api/relationships/overview",
        headers={"Authorization": "Bearer verified-but-unprivileged"},
    )

    assert response.status_code == 403
    assert response.get_json()["details"]["missing"] == ["records.view"]


@pytest.mark.database
def test_relationships_are_derived_from_the_schema_not_a_second_list(client, monkeypatch):
    """Every group corresponds to a real foreign key, in the right direction."""
    from src.core.data.db import session_scope
    from src.models.business import Customer

    headers = _authenticate(monkeypatch)
    with session_scope() as session:
        # A *live* one, and ordered. `limit(1)` on its own returns whichever row
        # PostgreSQL reaches first, which moves whenever anything updates the
        # table — a `--sync-tags` run was enough — and eventually returns a
        # soft-deleted customer the endpoint correctly refuses. A test that
        # passes on incidental physical ordering is a test that fails for a
        # reason unrelated to what it asserts.
        customer = session.scalars(
            select(Customer)
            .where(Customer.deleted_at.is_(None))
            .order_by(Customer.created_at.asc())
            .limit(1)
        ).one()
        customer_id = str(customer.id)

    response = client.get(f"{PREFIX}/api/relationships/customer/{customer_id}", headers=headers)

    assert response.status_code == 200
    body = response.get_json()
    assert body["root"]["id"] == customer_id
    assert body["root"]["resource_type"] == "customer"

    outbound = {group["relation"] for group in body["groups"] if group["direction"] == "outbound"}
    inbound = {group["relation"] for group in body["groups"] if group["direction"] == "inbound"}
    # Declared on `customers` as columns…
    assert outbound <= {"account_manager_id", "organization_id", "region_id"}
    # …and on other tables as columns pointing back at it.
    assert inbound <= {
        "tickets.customer_id", "orders.customer_id", "projects.customer_id",
    }
    for group in body["groups"]:
        assert group["total"] >= len(group["items"])
        assert group["items"], "a group with no rows should not be returned at all"
