"""One gesture over many records (§43, §75): bulk refusals and preview."""

from __future__ import annotations

import pytest

from tests.bulk_support import (  # noqa: F401
    BULK,
    PREVIEW,
    _authenticate,
    scratch,
    untouched_dataset,
)


def test_a_bulk_gesture_needs_a_bearer_token(client):
    assert client.post(BULK, json={"action": "delete", "ids": []}).status_code == 401
    assert client.post(PREVIEW, json={"action": "delete", "ids": []}).status_code == 401


@pytest.mark.database
def test_an_empty_selection_is_refused_rather_than_applied_to_nothing(client, monkeypatch):
    # Applying to zero rows would answer "0 changed" as a success, which is
    # indistinguishable from a selection the client failed to send.
    response = client.post(
        BULK, json={"action": "delete", "ids": []}, headers=_authenticate(monkeypatch)
    )
    assert response.status_code == 400
    assert "selection" in response.get_json()["details"]


@pytest.mark.database
def test_an_action_the_list_does_not_offer_is_refused(client, monkeypatch, scratch):
    response = client.post(
        BULK,
        json={"action": "archive", "ids": [scratch[0]["id"]]},
        headers=_authenticate(monkeypatch),
    )
    assert response.status_code == 400
    assert response.get_json()["details"]["allowed"] == ["update", "delete"]


@pytest.mark.database
def test_reading_the_list_does_not_carry_the_right_to_change_it(client, monkeypatch, scratch):
    # An analyst reads every record and writes none, and is told which
    # permission is missing rather than which route to use (§76).
    _authenticate(monkeypatch, "analyst", "analyst")
    headers = {"Authorization": "Bearer bulk-analyst"}
    body = {"action": "update", "ids": [scratch[0]["id"]], "changes": {"status": "DONE"}}

    refused = client.post(BULK, json=body, headers=headers)
    assert refused.status_code == 403
    assert refused.get_json()["details"]["missing"] == ["records.bulk", "records.update"]

    # But the *preview* answers, with the refusal as a counted reason. A 403
    # with no number in it tells a reader nothing about the selection they are
    # looking at.
    preview = client.post(PREVIEW, json=body, headers=headers)
    assert preview.status_code == 200
    assert preview.get_json()["refused"] == [
        {"reason": "Your role does not include records.update", "count": 1}
    ]
    assert preview.get_json()["eligible"] == 0


@pytest.mark.database
def test_the_preview_splits_hand_picked_from_filter_matched(client, monkeypatch, scratch):
    """The split §75 asks for, because the two halves are trusted differently.

    Somebody who ticked twelve boxes knows what is in them. Somebody who
    filtered does not, and a single total hides which of the two they are
    about to act on.
    """
    headers = _authenticate(monkeypatch)
    response = client.post(
        PREVIEW,
        json={
            "action": "update",
            "changes": {"priority": "LOW"},
            "selection": {
                "ids": [scratch[0]["id"]],
                # Every scratch task, by the title they share — the same
                # question the list would have run.
                "query": {"query_text": "Bulk scratch"},
            },
        },
        headers=headers,
    )
    assert response.status_code == 200
    body = response.get_json()

    assert body["total"] == 3
    assert body["by_hand"] == 1
    assert body["by_filter"] == 2
    # And which records, by name: a count on its own is not something somebody
    # can check before agreeing to it.
    assert {entry["title"] for entry in body["sample"]} == {
        "Bulk scratch 0",
        "Bulk scratch 1",
        "Bulk scratch 2",
    }
    assert body["describes"] == "3 tasks — 1 you selected and 2 matching the filter"


@pytest.mark.database
def test_the_preview_counts_the_rows_that_already_have_the_value(client, monkeypatch, scratch):
    # "3 selected, 3 already like that" is the answer that stops somebody
    # pressing a button that does nothing and then wondering whether it worked.
    response = client.post(
        PREVIEW,
        json={"action": "update", "changes": {"status": "NEW"},
              "ids": [record["id"] for record in scratch]},
        headers=_authenticate(monkeypatch),
    )
    body = response.get_json()
    assert body["refused"] == [{"reason": "Already has these values", "count": 3}]
    assert body["eligible"] == 0
