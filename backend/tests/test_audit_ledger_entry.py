"""Audit explorer HTTP contract (§21): audit ledger entry."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.audit_support import PREFIX, _authenticate, _plant, planted  # noqa: F401


@pytest.mark.database
def test_a_secret_never_reaches_the_diff(client, monkeypatch, planted):
    # §76. This plants the row directly, *without* going through
    # `core/audit.record`, so the raw values really are in the table — which
    # is the only way to assert that the endpoint itself redacts rather than
    # relying on every writer, present and future, to have done it.
    identifier = _plant(
        planted,
        before={"api_key": "live_sk_before", "label": "Billing"},
        after={"api_key": "live_sk_after", "label": "Billing EU"},
    )
    headers = _authenticate(monkeypatch)

    body = client.get(f"{PREFIX}/admin/audit/{identifier}", headers=headers).get_json()

    rendered = str(body)
    assert "live_sk_before" not in rendered
    assert "live_sk_after" not in rendered
    assert body["state_after"]["label"] == "Billing EU"


@pytest.mark.database
def test_an_impersonated_action_records_both_identities(client, monkeypatch, planted):
    identifier = _plant(
        planted,
        action="IMPERSONATE",
        actor_label="Uma User",
        impersonated=True,
        impersonator_label="Ada Administrator",
    )
    headers = _authenticate(monkeypatch)

    body = client.get(f"{PREFIX}/admin/audit/{identifier}", headers=headers).get_json()

    # Who the request was treated as, and who was actually at the keyboard.
    assert body["actor_label"] == "Uma User"
    assert body["impersonated"] is True
    assert body["impersonator_label"] == "Ada Administrator"


@pytest.mark.database
def test_an_entry_stays_readable_when_its_actor_is_gone(client, monkeypatch, planted):
    # `actor_label` is denormalised precisely so this holds: the row has no
    # actor_id at all and still names who acted.
    identifier = _plant(planted, actor_label="Departed Colleague", actor_id=None)
    headers = _authenticate(monkeypatch)

    body = client.get(f"{PREFIX}/admin/audit/{identifier}", headers=headers).get_json()

    assert body["actor_label"] == "Departed Colleague"
    assert body["actor_id"] is None


@pytest.mark.database
def test_a_missing_entry_is_a_404_and_a_bad_page_size_is_a_400(client, monkeypatch):
    headers = _authenticate(monkeypatch)

    assert client.get(f"{PREFIX}/admin/audit/{uuid4()}", headers=headers).status_code == 404
    assert client.get(f"{PREFIX}/admin/audit?page_size=9999", headers=headers).status_code == 400


@pytest.mark.database
def test_an_audit_row_rolls_back_with_the_change_it_describes():
    """`record` takes the caller's session, and this is why.

    An audit row that commits on its own is a trail claiming an update
    happened that was rolled back a millisecond later — the one failure mode
    that makes a ledger worse than no ledger, because it is *confidently*
    wrong. The docstring has promised this since it was written; nothing
    asserted it.

    Written through `record` and then rolled back, rather than through an
    endpoint: what is under test is the transaction, and an endpoint that
    happens to commit before failing would hide it.
    """
    from sqlalchemy import func, select

    from src.core import audit
    from src.core.data.db import session_scope
    from src.models.platform import AuditLog

    label = f"rollback probe {uuid4()}"

    def rows() -> int:
        with session_scope() as session:
            return session.scalar(
                select(func.count()).select_from(AuditLog).where(AuditLog.resource_label == label)
            ) or 0

    before = rows()

    with pytest.raises(RuntimeError):
        with session_scope() as session:
            audit.record(
                session,
                action="UPDATE",
                resource_type="task",
                resource_id=uuid4(),
                resource_label=label,
                principal=None,
                after={"status": "DONE"},
                message="a change that does not survive",
                activity=False,
            )
            session.flush()
            # The write it describes fails — a constraint, a concurrent edit, a
            # bug. The ledger has to fail with it.
            raise RuntimeError("the change failed after the row was appended")

    assert rows() == before
