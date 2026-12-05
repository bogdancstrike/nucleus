"""The graph workbench's right-click menu: expand a record, and find the path between two."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from sqlalchemy import select

from src.core.data.db import session_scope
from src.core.http.errors import ForbiddenError, NotFoundError, ValidationError
from src.services.records import relationships
from tests.explorer_support import PREFIX, _authenticate

pytestmark = pytest.mark.database

REL = f"{PREFIX}/api/relationships"
NODE = {"key", "id", "label", "summary", "entity", "entity_label", "explorable", "status", "anchor", "community",
        "degree", "updated_at"}


def _ticket_and_order():
    """A live ticket and a live order of the same customer: two hops apart, through it."""
    from src.models.business import Order, Ticket

    with session_scope() as session:
        pairs = session.execute(
            select(Ticket.id, Order.id, Ticket.customer_id).join(Order, Order.customer_id == Ticket.customer_id)
            .where(Ticket.deleted_at.is_(None), Order.deleted_at.is_(None)).limit(1)
        ).first()
    return f"ticket:{pairs[0]}", f"order:{pairs[1]}", f"customer:{pairs[2]}"


def test_expanding_a_record_returns_its_neighbours_in_the_network_shape(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    ticket, _order, customer = _ticket_and_order()
    body = client.get(f"{REL}/expand", query_string={"key": customer, "limit": 5}, headers=headers).get_json()
    assert set(body) == {"nodes", "edges", "has_more", "total"}
    keys = [node["key"] for node in body["nodes"]]
    assert keys[0] == customer and len(keys) <= 6 and body["total"] >= len(keys) - 1
    assert all(set(node) == NODE and node["anchor"] is False and node["community"] == "" for node in body["nodes"])
    assert all(set(e) == {"source", "target", "relation", "label", "bridge"} and not e["bridge"] for e in body["edges"])
    assert all(customer in (e["source"], e["target"]) or {e["source"], e["target"]} <= set(keys) for e in body["edges"])
    small = client.get(f"{REL}/expand", query_string={"key": ticket}, headers=headers).get_json()
    assert any(e["source"] == ticket and e["target"] == customer and e["relation"] == "customer_id"
               for e in small["edges"])


def test_expand_refuses_a_bad_key_and_hides_what_is_not_there(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    for bad in ("customer", "spaceship:1", "customer:not-a-uuid"):
        assert client.get(f"{REL}/expand", query_string={"key": bad}, headers=headers).status_code == 400, bad
    missing = "customer:00000000-0000-0000-0000-000000000000"
    assert client.get(f"{REL}/expand", query_string={"key": missing}, headers=headers).status_code == 404
    _t, _o, customer = _ticket_and_order()
    assert client.get(f"{REL}/expand", query_string={"key": customer, "limit": "many"},
                      headers=headers).status_code == 400
    assert client.get(f"{REL}/expand", query_string={"key": customer}).status_code == 401


def test_the_shortest_path_runs_from_to_and_stops_at_the_depth_cap(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    ticket, order, customer = _ticket_and_order()
    found = client.get(f"{REL}/path", query_string={"from": ticket, "to": order, "max_depth": 4},
                       headers=headers).get_json()
    assert found["found"] is True and found["depth"] == 2
    assert [n["key"] for n in found["nodes"]] == [ticket, customer, order]
    assert [(e["source"], e["target"]) for e in found["edges"]] == [(ticket, customer), (order, customer)]
    capped = client.get(f"{REL}/path", query_string={"from": ticket, "to": order, "max_depth": 1},
                        headers=headers).get_json()
    assert capped == {"found": False, "nodes": [], "edges": [], "depth": 0}
    itself = client.get(f"{REL}/path", query_string={"from": ticket, "to": ticket}, headers=headers).get_json()
    assert itself["found"] and itself["depth"] == 0 and len(itself["nodes"]) == 1


def test_no_path_within_reach_and_records_the_reader_cannot_see(app):
    from src.models.business import Device, Task
    from tests.personas import principal

    admin = principal(app, "admin")
    with session_scope() as session:
        task = session.scalars(select(Task).where(Task.deleted_at.is_(None), Task.project_id.is_(None))).first() \
            or session.scalars(select(Task).where(Task.deleted_at.is_(None))).first()
        device = session.scalars(select(Device).where(Device.deleted_at.is_(None),
                                                      Device.project_id != task.project_id)).first()
        none = relationships.shortest_path(session, f"task:{task.id}", f"device:{device.id}", principal=admin,
                                           max_depth=1)
        assert none["found"] is False

        blind = SimpleNamespace(require=lambda *a: None, can=lambda permission: False, user_id=admin.user_id)
        with pytest.raises(NotFoundError):
            relationships.expand(session, f"task:{task.id}", principal=blind)
        people = relationships.expand(session, f"users:{admin.user_id}", principal=blind)
        assert all(not node["explorable"] for node in people["nodes"])

        def refuse(*_a):
            raise ForbiddenError("no")

        with pytest.raises(ForbiddenError):
            relationships.shortest_path(session, f"task:{task.id}", f"task:{task.id}",
                                        principal=SimpleNamespace(require=refuse))
        with pytest.raises(ValidationError):
            relationships.shortest_path(session, "", f"task:{task.id}", principal=admin)
