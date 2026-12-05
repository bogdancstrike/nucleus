"""Comments on a record (§36), and the card's to-do list (§18): comments checklist."""

from __future__ import annotations

import pytest

from tests.comments_support import TASKS, _authenticate, task  # noqa: F401


@pytest.mark.database
def test_a_checklist_is_a_list_of_items_not_whatever_arrives(client, monkeypatch, task):
    # A JSONB column that stores anything a client sends is a second,
    # undocumented schema.
    response = client.put(
        f"{TASKS}/{task['id']}", json={"checklist": {"text": "not a list"}},
        headers=_authenticate(monkeypatch),
    )

    assert response.status_code == 400
