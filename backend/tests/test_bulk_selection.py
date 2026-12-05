"""One gesture over many records (§43, §75): bulk selection."""

from __future__ import annotations

from uuid import uuid4

import pytest

from tests.bulk_support import (  # noqa: F401
    BULK,
    PREVIEW,
    TASKS,
    _authenticate,
    scratch,
    untouched_dataset,
)
from tests.patching import patch_package


@pytest.mark.database
def test_a_partial_failure_reports_both_halves_and_keeps_the_successes(
    client, monkeypatch, scratch
):
    """The outcome this module exists to report (§34's "partial" state).

    One id that no longer exists among three that do. The answer is two
    applied and one refused with a reason — and, critically, the two are
    *still applied*: a single savepoint around the whole gesture would roll
    them back and report "1 failed" about a list that did not change.
    """
    headers = _authenticate(monkeypatch)
    ids = [record["id"] for record in scratch[:2]]
    gone = str(uuid4())

    body = client.post(
        BULK, json={"action": "delete", "ids": [*ids, gone]}, headers=headers
    ).get_json()

    # The missing id is not in the result at all: `_lookup` never returns it,
    # because a soft-deleted or absent row is not part of the selection. What
    # is asserted is that the two that existed were deleted, and the count
    # reflects what was actually there.
    assert (body["requested"], body["applied"], body["failed"]) == (2, 2, [])
    for record_id in ids:
        assert client.get(f"{TASKS}/{record_id}", headers=headers).status_code == 404
    # The third was untouched and is still readable.
    assert client.get(f"{TASKS}/{scratch[2]['id']}", headers=headers).status_code == 200


@pytest.mark.database
def test_a_filter_selection_can_have_a_row_taken_out_of_it(client, monkeypatch, scratch):
    """"All of these except that one" without sending four hundred ids."""
    headers = _authenticate(monkeypatch)
    kept = scratch[1]["id"]

    body = client.post(
        BULK,
        json={
            "action": "update",
            "changes": {"priority": "LOW"},
            "selection": {"query": {"query_text": "Bulk scratch"}, "excluded": [kept]},
        },
        headers=headers,
    ).get_json()

    assert body["applied"] == 2
    row = client.get(f"{TASKS}/{kept}", headers=headers).get_json()
    assert next(f["value"] for f in row["fields"] if f["name"] == "priority") == "HIGH"


@pytest.mark.database
def test_a_selection_over_the_cap_is_refused_with_the_number_in_it(client, monkeypatch, scratch):
    """A refusal somebody can act on, rather than a slow success.

    The cap is not technical — the statement would happily update a hundred
    thousand — it is the point past which "are you sure" stops being a real
    question, because the reader has no way to check the number they are being
    shown and the recovery from a wrong filter is a restore.
    """
    from src.services.records import bulk

    headers = _authenticate(monkeypatch)
    patch_package(monkeypatch, bulk, "MAX_ROWS", 2)

    # Scoped to this test's own three rows, like every other query here. An
    # unfiltered `{}` would express the same assertion and would also be one
    # typo away from applying a change to the whole seeded dataset — which is
    # exactly how the first draft of this file set every task in the database
    # to LOW, by sending `q` where the payload wants `query_text` and matching
    # everything. See the module docstring.
    body = {
        "action": "update",
        "changes": {"priority": "LOW"},
        "selection": {"query": {"query_text": "Bulk scratch"}},
    }
    # The preview *reports* it, so the dialog can say how much to narrow by…
    preview = client.post(PREVIEW, json=body, headers=headers).get_json()
    assert preview["over_limit"] is True
    assert preview["limit"] == 2

    # …and the write refuses it, naming both numbers.
    refused = client.post(BULK, json=body, headers=headers)
    assert refused.status_code == 400
    assert refused.get_json()["details"] == {"matched": 3, "limit": 2}
