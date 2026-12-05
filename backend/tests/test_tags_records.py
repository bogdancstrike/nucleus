"""Tags: tags records."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from tests.tags_support import (  # noqa: F401
    PREFIX,
    TAGS,
    _authenticate,
    _erase_tag,
    scratch_tag,
    scratch_task,
)


@pytest.mark.database
def test_retagging_is_on_the_record_s_own_history(client, monkeypatch, scratch_tag, scratch_task):
    """It is a change to the record, so it belongs beside every other edit.

    An audit row against the *tag* would put "the record's classification
    moved" on a page about the vocabulary, where nobody investigating the
    record would find it (§21).
    """
    from src.core.data.db import session_scope
    from src.models.platform import AuditLog

    headers = _authenticate(monkeypatch)
    client.put(
        f"{PREFIX}/api/records/task/{scratch_task['id']}/tags",
        json={"tags": [scratch_tag["name"]]},
        headers=headers,
    )

    with session_scope() as session:
        rows = session.scalars(
            select(AuditLog).where(
                AuditLog.resource_type == "task",
                AuditLog.resource_id == scratch_task["id"],
                AuditLog.action == "UPDATE",
            )
        ).all()
    assert any(
        (row.state_after or {}).get("tags") == [scratch_tag["name"]] for row in rows
    )


@pytest.mark.database
def test_removing_a_tag_takes_it_off_the_records_and_says_how_many(
    client, monkeypatch, scratch_tag, scratch_task
):
    """A deleted tag must not stay on the lists forever.

    That is the failure mode of a denormalised column with no single writer,
    and it is why the array is rewritten wherever a link went.
    """
    from src.core.data.db import session_scope
    from src.models.business import Task

    headers = _authenticate(monkeypatch)
    client.put(
        f"{PREFIX}/api/records/task/{scratch_task['id']}/tags",
        json={"tags": [scratch_tag["name"]]},
        headers=headers,
    )

    removed = client.delete(f"{TAGS}/{scratch_tag['id']}", headers=headers)
    assert removed.status_code == 200
    # The consequence, counted: "remove urgent" and "remove urgent from nine
    # records" are different decisions.
    assert removed.get_json()["records"] == 1

    with session_scope() as session:
        assert not (session.get(Task, scratch_task["id"]).tags or [])


@pytest.mark.database
def test_renaming_a_tag_rewrites_it_wherever_it_appears(
    client, monkeypatch, scratch_tag, scratch_task
):
    """The reason the links are the truth.

    Without them a rename would be a thousand string replacements nobody could
    undo; with them it is one row and a resync.
    """
    from src.core.data.db import session_scope
    from src.models.business import Task

    headers = _authenticate(monkeypatch)
    client.put(
        f"{PREFIX}/api/records/task/{scratch_task['id']}/tags",
        json={"tags": [scratch_tag["name"]]},
        headers=headers,
    )
    renamed = f"{scratch_tag['name']}-renamed"
    try:
        response = client.put(
            f"{TAGS}/{scratch_tag['id']}", json={"name": renamed}, headers=headers
        )
        assert response.status_code == 200

        with session_scope() as session:
            assert (session.get(Task, scratch_task["id"]).tags or []) == [renamed]
    finally:
        _erase_tag(renamed)


@pytest.mark.database
def test_the_usage_count_follows_the_links(client, monkeypatch, scratch_tag, scratch_task):
    # The manager sorts by it, which makes it worth exactly as much as its
    # accuracy.
    headers = _authenticate(monkeypatch)
    url = f"{PREFIX}/api/records/task/{scratch_task['id']}/tags"

    def usage() -> int:
        body = client.get(TAGS, headers=headers).get_json()
        return next(
            tag["usage_count"] for tag in body["items"] if tag["id"] == scratch_tag["id"]
        )

    assert usage() == 0
    client.put(url, json={"tags": [scratch_tag["name"]]}, headers=headers)
    assert usage() == 1
    client.put(url, json={"tags": []}, headers=headers)
    assert usage() == 0
