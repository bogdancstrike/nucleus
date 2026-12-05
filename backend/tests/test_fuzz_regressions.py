"""Inputs the live fuzzer turned into 500s, each now a 400."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from tests.personas import PREFIX, sign_in

pytestmark = pytest.mark.database


@pytest.fixture
def as_deployed(app, monkeypatch):
    """Exceptions handled the way gunicorn sees them, not propagated as in TESTING.

    Under TESTING Flask-RESTX re-raises to Flask's own handler, which already
    answered 400 — the live API answered 500 from RESTX's default handler.
    """
    monkeypatch.setitem(app.config, "TESTING", False)
    monkeypatch.setitem(app.config, "PROPAGATE_EXCEPTIONS", False)


@pytest.mark.parametrize("path", [
    "/admin/users?q=%00",
    "/api/approvals?status=%00",
    "/api/contracts/calendar?q=%00",
])
def test_a_nul_byte_in_a_query_is_a_400(client, monkeypatch, as_deployed, path):
    headers = sign_in(monkeypatch, "admin")
    answer = client.get(f"{PREFIX}{path}", headers=headers)
    assert answer.status_code == 400, answer.get_data(as_text=True)
    assert answer.get_json()["error"] == "validation_error"


def test_a_nul_byte_in_a_body_is_a_400(client, monkeypatch, as_deployed):
    headers = sign_in(monkeypatch, "admin")
    answer = client.post(f"{PREFIX}/api/kanban/boards", headers=headers, json={"name": "a\u0000b"})
    assert answer.status_code == 400, answer.get_data(as_text=True)


@pytest.mark.parametrize("days", ["abc", "1.5", "NaN", "true"])
def test_the_contract_board_refuses_a_closed_window_that_is_not_days(client, monkeypatch, days):
    headers = sign_in(monkeypatch, "admin")
    answer = client.get(f"{PREFIX}/api/contracts/board?closed_days={days}", headers=headers)
    assert answer.status_code == 400, answer.get_data(as_text=True)


@pytest.mark.parametrize("days", ["999999999999", "-99999999999"])
def test_the_contract_board_clamps_an_enormous_window(client, monkeypatch, days):
    headers = sign_in(monkeypatch, "admin")
    answer = client.get(f"{PREFIX}/api/contracts/board?closed_days={days}", headers=headers)
    assert answer.status_code == 200, answer.get_data(as_text=True)


@pytest.mark.parametrize("limit", ["abc", "1.5", "1e9"])
def test_automation_runs_refuse_a_limit_that_is_not_a_number(client, monkeypatch, limit):
    from src.core.data.db import session_scope
    from src.models.platform import AlertRule

    with session_scope() as session:
        rule_id = session.scalars(select(AlertRule.id).limit(1)).first()
    if rule_id is None:
        pytest.skip("no automation rule seeded")
    headers = sign_in(monkeypatch, "admin")
    answer = client.get(f"{PREFIX}/api/automations/rules/{rule_id}/runs?limit={limit}", headers=headers)
    assert answer.status_code == 400, answer.get_data(as_text=True)


def test_two_first_requests_with_one_new_token_record_one_session(app):
    """The second of two simultaneous first requests found no row and inserted
    a twin: a 500 on `ix_user_sessions_token_id`. Now it is a no-op."""
    import uuid

    from src.core.auth.sessions import touch_session
    from src.core.data.db import session_scope
    from src.models.identity import User, UserSession

    sid = f"race-{uuid.uuid4().hex}"
    claims = {"sid": sid, "exp": 4102444800}
    with app.test_request_context("/"):
        with session_scope() as session:
            user = session.scalars(select(User).where(User.username == "user")).one()
            touch_session(session, user, claims)
        with session_scope() as session:
            user = session.scalars(select(User).where(User.username == "user")).one()
            # The race: this request looked before the other one committed.
            real_scalar = session.scalar
            session.scalar = lambda statement, *a, **k: None  # type: ignore[method-assign]
            try:
                touch_session(session, user, claims)
            finally:
                session.scalar = real_scalar  # type: ignore[method-assign]
        with session_scope() as session:
            rows = session.scalars(select(UserSession).where(UserSession.token_id == sid)).all()
            assert len(rows) == 1 and rows[0].is_current


def test_the_public_health_status_does_not_fingerprint_the_process(client, monkeypatch):
    anonymous = client.get(f"{PREFIX}/health/status").get_json()
    assert not {"host", "pid", "python"} & set(anonymous)
    assert "checks" in anonymous and "status" in anonymous
    viewer = client.get(f"{PREFIX}/health/status", headers=sign_in(monkeypatch, "user")).get_json()
    assert not {"host", "pid", "python"} & set(viewer)
    operator = client.get(f"{PREFIX}/health/status", headers=sign_in(monkeypatch, "admin")).get_json()
    assert {"host", "pid", "python"} <= set(operator)


def test_a_404_does_not_suggest_routes(client, monkeypatch, as_deployed):
    from werkzeug.exceptions import NotFound

    headers = sign_in(monkeypatch, "admin")
    # A RESTX resource raising werkzeug's NotFound is where "did you mean" was added.
    monkeypatch.setattr("src.services.work.kanban.board_view.board",
                        lambda *a, **k: (_ for _ in ()).throw(NotFound()))
    answer = client.get(f"{PREFIX}/api/kanban/boards/00000000-0000-0000-0000-000000000000", headers=headers)
    assert answer.status_code == 404
    assert "did you mean" not in answer.get_data(as_text=True).lower()
