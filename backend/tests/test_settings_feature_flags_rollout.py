"""System settings and feature flags (§11, §27): settings feature flags rollout."""

from __future__ import annotations

from sqlalchemy import select

from src.core.data.db import session_scope
from src.services.platform import settings as service
from tests.settings_support import (  # noqa: F401
    FLAGS,
    _Flag,
    _authenticate,
    pytestmark,
)


def test_toggling_a_flag_is_audited(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    client.post(FLAGS, json={"key": "audit-test", "name": "Audit test"}, headers=headers)
    try:
        client.put(f"{FLAGS}/audit-test", json={"enabled": True}, headers=headers)

        from src.models.platform import AuditLog

        with session_scope() as session:
            entry = session.scalars(
                select(AuditLog)
                .where(
                    AuditLog.resource_type == "feature_flag",
                    AuditLog.resource_label == "Audit test",
                    AuditLog.action == "FLAG_CHANGE",
                )
                .order_by(AuditLog.occurred_at.desc())
            ).first()
        assert entry is not None
        assert entry.state_before["enabled"] is False
        assert entry.state_after["enabled"] is True
    finally:
        client.put(f"{FLAGS}/audit-test", json={"enabled": False}, headers=headers)
        client.delete(f"{FLAGS}/audit-test", headers=headers)


def test_a_flag_that_is_off_is_off_for_everybody():
    from uuid import uuid4

    flag = _Flag(enabled=False, rollout_percentage=100, target_roles=["ADMINISTRATOR"])
    assert service.is_on(flag, user_id=uuid4(), role_code="ADMINISTRATOR") is False


def test_a_named_person_always_has_it():
    """That is what naming them is for — it beats the percentage."""
    from uuid import uuid4

    me = uuid4()
    flag = _Flag(rollout_percentage=0, target_user_ids=[str(me)])
    assert service.is_on(flag, user_id=me, role_code="VIEWER") is True
    assert service.is_on(flag, user_id=uuid4(), role_code="VIEWER") is False


def test_a_role_target_beats_the_percentage():
    from uuid import uuid4

    flag = _Flag(rollout_percentage=0, target_roles=["MANAGER"])
    assert service.is_on(flag, user_id=uuid4(), role_code="MANAGER") is True
    assert service.is_on(flag, user_id=uuid4(), role_code="VIEWER") is False


def test_a_hundred_per_cent_is_everybody_and_nought_is_nobody():
    from uuid import uuid4

    assert service.is_on(_Flag(rollout_percentage=100), user_id=uuid4(), role_code=None) is True
    # Enabled with no rollout and no targets means "on for the people it
    # names", which is nobody — a flag claiming to be on for everybody at
    # nought per cent would make the number meaningless.
    assert service.is_on(_Flag(rollout_percentage=0), user_id=uuid4(), role_code=None) is False


def test_a_partial_rollout_is_stable_for_one_person():
    """A flag that flickered on and off between requests would be worse than
    no flag: the feature would half-appear and every bug report about it would
    be unreproducible."""
    from uuid import uuid4

    flag = _Flag(rollout_percentage=50)
    me = uuid4()
    answers = {service.is_on(flag, user_id=me, role_code=None) for _ in range(50)}
    assert len(answers) == 1


def test_a_partial_rollout_reaches_roughly_the_share_it_names():
    from uuid import uuid4

    flag = _Flag(rollout_percentage=30)
    people = [uuid4() for _ in range(600)]
    reached = sum(1 for person in people if service.is_on(flag, user_id=person, role_code=None))
    # Wide bounds on purpose: the claim is that the number *means* something,
    # not that a hash is uniform to two decimal places.
    assert 120 <= reached <= 240, reached


def test_a_partial_rollout_reaches_nobody_it_cannot_identify():
    """An anonymous caller has no stable bucket, so the honest answer is no."""
    assert service.is_on(_Flag(rollout_percentage=50), user_id=None, role_code=None) is False
