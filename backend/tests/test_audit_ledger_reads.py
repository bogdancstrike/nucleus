"""Audit explorer HTTP contract (§21): audit ledger reads."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.audit_support import PREFIX, _authenticate, _plant, planted  # noqa: F401


@pytest.mark.database
def test_the_ledger_is_read_only(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    identifier = uuid4()

    # No writer is mounted, so none of these can reach a handler. An audit
    # trail with a DELETE is a trail whose missing entry proves nothing.
    for call in (
        client.post(f"{PREFIX}/admin/audit", headers=headers, json={}),
        client.put(f"{PREFIX}/admin/audit/{identifier}", headers=headers, json={}),
        client.delete(f"{PREFIX}/admin/audit/{identifier}", headers=headers),
    ):
        assert call.status_code in (404, 405)


@pytest.mark.database
def test_a_timeline_is_scoped_to_one_record_and_refuses_to_be_the_ledger(
    client, monkeypatch, planted
):
    resource_id = str(uuid4())
    for _ in range(3):
        _plant(planted, resource_type="audit_test_entity", resource_id=resource_id)
    _plant(planted, resource_type="audit_test_entity", resource_id=str(uuid4()))
    headers = _authenticate(monkeypatch)

    scoped = client.get(
        f"{PREFIX}/api/audit/timeline?resource_type=audit_test_entity&resource_id={resource_id}",
        headers=headers,
    )
    unscoped = client.get(f"{PREFIX}/api/audit/timeline", headers=headers)

    assert scoped.status_code == 200
    assert scoped.get_json()["total"] == 3
    assert {item["resource_id"] for item in scoped.get_json()["items"]} == {resource_id}
    # Without a resource this would be the whole ledger behind records.view.
    assert unscoped.status_code == 400


@pytest.mark.database
def test_a_thread_reads_the_records_this_one_is_joined_to(client, monkeypatch, planted):
    """The cross-record timeline (§48).

    A ticket's own history says when its severity changed; the *thread* says
    that the account it was filed against was edited an hour earlier. That is
    usually the actual story, and reading it otherwise means opening four
    history tabs and merging them by eye.

    The neighbours come from the relationship graph, so this asserts the two
    ends of one claim: entries from a joined record appear, and entries from
    an unrelated one of the same kind do not.
    """
    from sqlalchemy import select

    from src.core.data.db import session_scope
    from src.models.business import Ticket

    headers = _authenticate(monkeypatch)
    with session_scope() as session:
        ticket = session.scalars(
            select(Ticket).where(Ticket.customer_id.isnot(None), Ticket.deleted_at.is_(None))
        ).first()
        assert ticket is not None, "the seed has no ticket filed against a customer"
        ticket_id, customer_id = str(ticket.id), str(ticket.customer_id)
        other = session.scalars(
            select(Ticket).where(
                Ticket.customer_id.isnot(None),
                Ticket.customer_id != ticket.customer_id,
                Ticket.deleted_at.is_(None),
            )
        ).first()
        assert other is not None
        stranger_id = str(other.id)

    _plant(planted, resource_type="ticket", resource_id=ticket_id, message="severity raised")
    _plant(planted, resource_type="customer", resource_id=customer_id, message="account edited")
    _plant(planted, resource_type="ticket", resource_id=stranger_id, message="somebody else")

    alone = client.get(
        f"{PREFIX}/api/audit/timeline?resource_type=ticket&resource_id={ticket_id}",
        headers=headers,
    ).get_json()
    threaded = client.get(
        f"{PREFIX}/api/audit/timeline?resource_type=ticket&resource_id={ticket_id}&thread=true",
        headers=headers,
    ).get_json()

    messages = lambda body: {item["message"] for item in body["items"]}  # noqa: E731
    assert "severity raised" in messages(alone)
    assert "account edited" not in messages(alone)

    # The joined record's history is in the thread, and the stranger's is not:
    # "everything about this kind of thing" would be the ledger.
    assert {"severity raised", "account edited"} <= messages(threaded)
    assert "somebody else" not in messages(threaded)

    # And it says whose history it is merging, rather than showing entries
    # from records nobody named.
    assert threaded["thread"] is True
    named = {(item["resource_type"], item["resource_id"]) for item in threaded["subjects"]}
    assert ("ticket", ticket_id) in named
    assert ("customer", customer_id) in named
    assert alone["thread"] is False
