"""Data quality (§65): quality datasets."""

from __future__ import annotations

import pytest

from tests.quality_support import QUALITY, _authenticate  # noqa: F401


@pytest.mark.database
def test_one_dataset_can_be_asked_on_its_own(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    body = client.get(f"{QUALITY}?resource_type=order", headers=headers).get_json()

    assert {finding["resource_type"] for finding in body["findings"]} == {"order"}
    # The summary the list's own indicator reads agrees with the page.
    summary = client.get(f"{QUALITY}/order", headers=headers).get_json()
    assert summary["failing"] == body["totals"]["failing"]
    assert summary["records"] == body["totals"]["records"]


@pytest.mark.database
def test_the_indicator_names_the_worst_thing_found(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    summary = client.get(f"{QUALITY}/order", headers=headers).get_json()

    # One colour rather than three, and it is the worst — a chip that showed
    # the commonest grade would say "info" over a contradiction.
    if summary["by_severity"]["CRITICAL"]:
        assert summary["worst"] == "CRITICAL"
    elif summary["by_severity"]["WARNING"]:
        assert summary["worst"] == "WARNING"
    elif summary["by_severity"]["INFO"]:
        assert summary["worst"] == "INFO"
    else:
        assert summary["worst"] == ""
