"""Onboarding (§38): a checklist per role, and sample data that comes back out: onboarding run."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from src.core.data.db import session_scope
from src.services.platform import onboarding as service

pytestmark = pytest.mark.database


def test_a_check_that_cannot_run_counts_as_not_done(monkeypatch):
    from src.core.auth import Principal
    from src.models.identity import User

    def broken(_session, _user):
        raise RuntimeError("no")

    monkeypatch.setitem(service.S, "tour", service.Step("tour", "t", "d", "/", "a", None, broken))
    with session_scope() as session:
        user = session.scalar(select(User).where(User.username == "user"))
        principal = Principal(user_id=user.id, subject="", email="", username="user", full_name="Uma",
                              role_code="VIEWER", permissions=frozenset({"records.view"}))
        steps = service.checklist(session, principal=principal)["steps"]
        assert next(s for s in steps if s["key"] == "tour")["state"] == "todo"
