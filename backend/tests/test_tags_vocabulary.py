"""Tags: tags vocabulary."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from src.services.records import tags as service
from tests.tags_support import PREFIX, _authenticate, scratch_tag, scratch_task  # noqa: F401


@pytest.mark.database
def test_applying_a_tag_writes_the_links_and_the_derived_array(
    client, monkeypatch, scratch_tag, scratch_task
):
    """The property the whole design rests on.

    The links are the truth; the array is a cache with one writer. Both are
    read back from the database, because a service that returned the right
    answer and stored a different one is exactly the defect this replaces.
    """
    from src.core.data.db import session_scope
    from src.models.business import Task
    from src.models.content import TagLink

    headers = _authenticate(monkeypatch)
    url = f"{PREFIX}/api/records/task/{scratch_task['id']}/tags"

    response = client.put(url, json={"tags": [scratch_tag["name"], "urgent"]}, headers=headers)
    assert response.status_code == 200
    assert {tag["name"] for tag in response.get_json()["items"]} == {
        scratch_tag["name"], "urgent"
    }

    with session_scope() as session:
        links = session.scalars(
            select(TagLink).where(
                TagLink.resource_type == "task",
                TagLink.resource_id == scratch_task["id"],
            )
        ).all()
        assert len(links) == 2
        task = session.get(Task, scratch_task["id"])
        # The derived array agrees, sorted, without anybody having written it.
        assert sorted(task.tags or []) == sorted([scratch_tag["name"], "urgent"])


@pytest.mark.database
def test_the_whole_set_is_sent_so_a_tag_is_removed_by_omission(
    client, monkeypatch, scratch_tag, scratch_task
):
    """Never add-one and remove-one.

    Two people editing the same record's tags with those interleave into a set
    neither of them chose, and each sees their own change land and the other's
    vanish.
    """
    from src.core.data.db import session_scope
    from src.models.business import Task

    headers = _authenticate(monkeypatch)
    url = f"{PREFIX}/api/records/task/{scratch_task['id']}/tags"

    client.put(url, json={"tags": [scratch_tag["name"], "urgent"]}, headers=headers)
    left = client.put(url, json={"tags": ["urgent"]}, headers=headers)
    assert [tag["name"] for tag in left.get_json()["items"]] == ["urgent"]

    with session_scope() as session:
        assert (session.get(Task, scratch_task["id"]).tags or []) == ["urgent"]


@pytest.mark.database
def test_a_tag_that_does_not_exist_is_refused_rather_than_created(
    client, monkeypatch, scratch_task
):
    # A typo would otherwise become a permanent member of a shared vocabulary,
    # which is exactly what having a vocabulary prevents.
    headers = _authenticate(monkeypatch)
    response = client.put(
        f"{PREFIX}/api/records/task/{scratch_task['id']}/tags",
        json={"tags": ["urgnet"]},
        headers=headers,
    )
    assert response.status_code == 400
    assert response.get_json()["details"]["unknown"] == ["urgnet"]


@pytest.mark.database
def test_more_tags_than_a_record_can_carry_is_refused_with_both_numbers(
    client, monkeypatch, scratch_task
):
    headers = _authenticate(monkeypatch)
    response = client.put(
        f"{PREFIX}/api/records/task/{scratch_task['id']}/tags",
        json={"tags": [f"tag-{index}" for index in range(service.MAX_PER_RECORD + 3)]},
        headers=headers,
    )
    assert response.status_code == 400
    assert response.get_json()["details"] == {
        "tags": service.MAX_PER_RECORD + 3,
        "limit": service.MAX_PER_RECORD,
    }


@pytest.mark.database
def test_reading_a_record_does_not_carry_the_right_to_tag_it(
    client, monkeypatch, scratch_task
):
    # Applying a tag is an edit to the record, and an analyst writes nothing.
    _authenticate(monkeypatch, "analyst", "analyst")
    headers = {"Authorization": "Bearer tags-analyst"}
    url = f"{PREFIX}/api/records/task/{scratch_task['id']}/tags"

    assert client.get(url, headers=headers).status_code == 200
    assert client.get(url, headers=headers).get_json()["can_apply"] is False
    refused = client.put(url, json={"tags": ["urgent"]}, headers=headers)
    assert refused.status_code == 403
    assert refused.get_json()["details"]["missing"] == ["records.update"]
