"""A live socket stops when the credential it opened with stops."""

from __future__ import annotations

import time
import uuid

import pytest

from src.core.auth.socket_validity import still_valid


def test_an_expired_token_ends_the_socket():
    now = time.time()
    assert still_valid({"exp": now + 60}, at=now)
    assert not still_valid({"exp": now - 3600}, at=now)
    assert still_valid({"exp": "garbage"}, at=now)  # unreadable: the connect check already passed


@pytest.mark.database
def test_a_signed_out_session_ends_the_socket(app):
    from sqlalchemy import select

    from src.core.utils.clock import now
    from src.core.data.db import session_scope
    from src.models.identity import User, UserSession

    sid = f"ws-{uuid.uuid4().hex}"
    with session_scope() as session:
        user = session.scalars(select(User).where(User.username == "user")).one()
        session.add(UserSession(user_id=user.id, token_id=sid))
    claims = {"exp": time.time() + 600, "sid": sid}
    assert still_valid(claims)
    with session_scope() as session:
        row = session.scalars(select(UserSession).where(UserSession.token_id == sid)).one()
        row.revoked_at = now()
    assert not still_valid(claims)
    assert still_valid({"exp": time.time() + 600, "sid": "never-seen"})


def test_the_socket_token_comes_from_the_subprotocol_then_the_query_string():
    from types import SimpleNamespace

    from src.api.collaboration.websocket import _token_from

    def request(protocols="", **args):
        return SimpleNamespace(headers={"Sec-WebSocket-Protocol": protocols}, args=args)

    assert _token_from(request("bearer, abc.def")) == "abc.def"
    assert _token_from(request("Authorization,  t0k")) == "t0k"
    assert _token_from(request("bearer", token="from-query")) == "from-query"
    assert _token_from(request()) is None
