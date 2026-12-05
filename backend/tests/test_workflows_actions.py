"""Condition → action automation (§49). — Actions — workflows actions."""

from __future__ import annotations

from sqlalchemy import select

from src.core.data.db import session_scope
from tests.workflows_support import (  # noqa: F401
    RULES,
    _authenticate,
    _condition,
    _mine,
    _rule,
    _run,
    pytestmark,
)


def test_a_failing_action_is_recorded_and_does_not_take_the_others_with_it(
    client, monkeypatch):
    """A webhook whose host is down must not lose the notification beside it."""
    from src.config import Config

    # The loopback is refused by default (`core.http.outbound`); allowed here so
    # the failure is a refused connection rather than the address check.
    monkeypatch.setattr(Config, "OUTBOUND_ALLOW_PRIVATE", True)
    headers = _authenticate(monkeypatch)
    rule = _rule(
        client,
        headers,
        actions=[
            # Port 1 on the loopback refuses instantly, so this test needs no
            # network and no sleep.
            {"kind": "WEBHOOK", "url": "http://127.0.0.1:1/hook"},
            {"kind": "NOTIFY", "recipients": {"owner": True}},
        ],
    )

    answer = _run(client, headers, rule["id"], dry_run=False)
    assert answer["by_action"]["WEBHOOK"]["failed"] > 0
    assert answer["by_action"]["NOTIFY"]["ok"] > 0
    # And the run itself succeeded: the rule is working, one of its actions is
    # not, and the page can say exactly that.
    assert answer["error"] is None

    with session_scope() as session:
        assert session.scalars(_mine(rule["id"])).first() is not None


def test_raising_a_task_puts_it_in_the_normal_queue(client, monkeypatch):
    """Not a private automation queue: the follow-up has to be visible work."""
    headers = _authenticate(monkeypatch)
    rule = _rule(
        client,
        headers,
        name="Chase the new work",
        actions=[{"kind": "TASK", "title": "Follow up on {record}", "priority": "HIGH"}],
    )
    _run(client, headers, rule["id"], dry_run=False)

    from src.models.business import Task

    with session_scope() as session:
        raised = session.scalars(
            select(Task).where(Task.title.like("Follow up on %"))
        ).all()
    assert raised
    assert all(item.reference.startswith("TSK-") for item in raised)
    assert all(item.priority == "HIGH" for item in raised)
    # `{record}` was filled from the record, so the task says what it is about.
    assert all(item.title != "Follow up on {record}" for item in raised)


def test_an_email_action_is_queued_into_the_mailbox_and_says_so(
    client, monkeypatch):
    """OUTBOX rather than SENT: nothing has transported it, and the folder is
    the whole claim the row makes."""
    headers = _authenticate(monkeypatch)
    rule = _rule(
        client,
        headers,
        actions=[
            {"kind": "EMAIL", "recipients": {"role": "MANAGER"},
             "subject": "{rule} matched {record}"}
        ],
    )
    _run(client, headers, rule["id"], dry_run=False)

    from src.models.content import EmailMessage

    with session_scope() as session:
        queued = session.scalars(
            select(EmailMessage).where(EmailMessage.folder == "OUTBOX")
        ).all()
    assert queued
    assert all(item.to_recipients for item in queued), "addressed to the role's holders"
    assert all("{rule}" not in (item.subject or "") for item in queued)


def test_an_email_naming_a_template_that_does_not_exist_is_refused_on_save(
    client, monkeypatch
):
    headers = _authenticate(monkeypatch)
    response = client.post(
        RULES,
        json={"name": "Uses a missing template", "resource_type": "task",
              "condition_tree": _condition(),
              "actions": [{"kind": "EMAIL", "recipients": {"owner": True},
                           "template": "no-such-template"}]},
        headers=headers,
    )
    assert response.status_code == 400
    assert "no-such-template" in response.get_json()["message"]
