"""Shared fixtures and helpers for the sla policies tests."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
from sqlalchemy import select

from src.config import Config
from src.core.data.db import session_scope
from src.models.decisions.sla import BusinessCalendar
from src.services.decisions import sla
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


SLA = f"{PREFIX}/api/sla"


OFFICE = BusinessCalendar(
    name="Office", timezone="Europe/Berlin",
    hours={day: [["09:00", "17:00"]] for day in ("mon", "tue", "wed", "thu", "fri")},
    holidays=[{"date": "2026-12-25", "name": "Christmas Day"}],
)


def _at(text: str) -> datetime:
    return datetime.fromisoformat(text)


@pytest.fixture()
def as_(monkeypatch):
    roles = {"admin": "administrator", "manager": "manager", "operator": "operator"}

    def claims(token):
        name = token.split("-", 1)[1]
        return persona_claims(name, roles[name], sid=f"sla-{name}")

    monkeypatch.setattr("src.core.auth.tokens.verify_token", claims)
    return lambda name: {"Authorization": f"Bearer sla-{name}"}


@pytest.fixture()
def restore_clocks():
    """Policies a test made are swept by the conftest; the tickets they touched
    are recomputed against what remains, so the demo's deadlines are its own."""
    yield
    from src.models.decisions.sla import SlaPolicy

    with session_scope() as session:
        for row in session.scalars(select(SlaPolicy).where(SlaPolicy.name.like("Test %"))).all():
            row.deleted_at = row.deleted_at or datetime.now(UTC)
        session.flush()
        sla.recompute_all(session)


def _open_ticket():
    from src.models.business import Ticket

    with session_scope() as session:
        ticket = session.scalars(select(Ticket).where(Ticket.deleted_at.is_(None), Ticket.status == "OPEN",
                                                      Ticket.category == "BUG",
                                                      Ticket.customer_id.is_not(None))).first()
        return str(ticket.id), ticket.priority, str(ticket.customer_id)
