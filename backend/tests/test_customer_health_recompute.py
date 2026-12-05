"""Customer health (§12): a weighted model from tickets, orders and usage, with trend: customer health recompute."""

from __future__ import annotations

from uuid import uuid4

import pytest

from src.core.http.errors import ForbiddenError, NotFoundError, ValidationError
from src.services.records import customer_health as service
from tests.customer_health_support import PREFIX, _auth  # noqa: F401


@pytest.mark.database
def test_a_band_drop_notifies_the_account_manager_or_the_configurers(monkeypatch):
    from sqlalchemy import select

    from src.core.data.db import session_scope
    from src.models.business import Customer
    from src.models.identity import User
    from src.models.platform import Notification
    from src.models.records_analytics import CustomerHealth

    with session_scope() as session:
        manager = session.scalars(select(User).where(User.username == "manager")).first()
        managed = Customer(code=f"CUS-H{uuid4().hex[:6]}", name="Drop probe managed", account_manager_id=manager.id)
        orphan = Customer(code=f"CUS-H{uuid4().hex[:6]}", name="Drop probe orphan")
        session.add_all([managed, orphan])
        session.flush()
        ids = [managed.id, orphan.id]
        service.recompute(session, notify=False, customer_ids=ids)
        for row in session.scalars(select(CustomerHealth).where(CustomerHealth.customer_id.in_(ids))):
            row.band = "HEALTHY"
        session.flush()
        result = service.recompute(session, notify=True, customer_ids=ids)
        assert result["dropped"] == 2
        to_manager = session.scalars(select(Notification).where(
            Notification.group_key == f"health:{managed.id}")).all()
        assert [n.user_id for n in to_manager] == [manager.id]
        assert "dropped to" in to_manager[0].title
        to_configurers = session.scalars(select(Notification).where(
            Notification.group_key == f"health:{orphan.id}")).all()
        assert len(to_configurers) >= 1
        health = session.scalars(select(CustomerHealth).where(CustomerHealth.customer_id == managed.id)).first()
        assert health.previous_band == "HEALTHY"
        assert health.band_changed_at is not None
        # And improving back is counted, not alerted.
        health.band = "CRITICAL"
        session.flush()
        again = service.recompute(session, notify=True, customer_ids=[managed.id])
        assert again["improved"] == 1


@pytest.mark.database
def test_recompute_of_nobody_is_a_no_op():
    from src.core.data.db import session_scope

    with session_scope() as session:
        assert service.recompute(session, notify=False, customer_ids=[uuid4()])["customers"] == 0


@pytest.mark.database
def test_recompute_with_a_principal_requires_configure():
    from src.core.data.db import session_scope

    class Viewer:
        def require(self, *_):
            raise ForbiddenError("no")

    with session_scope() as session:
        with pytest.raises(ForbiddenError):
            service.recompute(session, principal=Viewer())


@pytest.mark.database
def test_customers_list_filters_and_sorts_by_health(client, monkeypatch):
    headers = _auth(monkeypatch)
    body = client.post(f"{PREFIX}/api/explorer/query", json={
        "resource_type": "customer", "columns": ["name", "health_score", "health_band"],
        "filters": {"health_band": "CRITICAL"}, "sort": "health_score", "order": "asc", "page_size": 10,
        "facets": True,
    }, headers=headers).get_json()
    assert body["items"], body
    assert all(item["health_band"] == "CRITICAL" for item in body["items"])
    scores = [item["health_score"] for item in body["items"]]
    assert scores == sorted(scores)
    assert "health_band" in body["facets"]


def test_unknown_customer_raises_not_found_without_http(monkeypatch):
    class Session:
        def scalars(self, *_):
            class R:
                def first(self):
                    return None
            return R()

    class Admin:
        def require(self, *_):
            return None

    with pytest.raises(NotFoundError):
        service.customer(Session(), uuid4(), principal=Admin())
    with pytest.raises(ValidationError):
        service.save_model(None, [], principal=Admin())
