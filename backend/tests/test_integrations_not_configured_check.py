"""Connected systems (§26): what this platform talks to, and whether it works: integrations not configured check."""

from __future__ import annotations

from tests.integrations_support import (  # noqa: F401
    INTEGRATIONS,
    _any,
    _authenticate,
    _restore,
    _unconfigured,
    pytestmark,
)


def test_a_check_says_it_did_not_reach_the_provider(client, monkeypatch):
    """The claim worth asserting most. Reporting a connection nothing attempted
    would be the worst lie available on this screen."""
    headers = _authenticate(monkeypatch)
    row = _any(client, headers, configured=True)

    answer = client.post(f"{INTEGRATIONS}/{row['id']}/check", headers=headers)
    assert answer.status_code == 200
    body = answer.get_json()
    assert body["reached_provider"] is False
    assert body["configured"] is True
    # And says where to make it real, rather than leaving somebody to wonder
    # why a green tick means nothing.
    assert "does not contact" in body["note"]


def test_a_check_on_an_incomplete_one_names_the_settings(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    row, original = _unconfigured(client, headers)
    try:
        body = client.post(f"{INTEGRATIONS}/{row['id']}/check", headers=headers).get_json()
        assert body["configured"] is False
        assert body["missing_settings"]
        assert body["missing_settings"][0] in body["note"]
    finally:
        _restore(row["id"], original)


def test_a_failed_check_is_recorded_as_a_check(client, monkeypatch):
    """Worded so nobody mistakes it for the provider's own message — an
    operator reading "401 from the provider" that the platform invented would
    chase the wrong thing entirely."""
    headers = _authenticate(monkeypatch)
    row, original = _unconfigured(client, headers)
    try:
        client.post(f"{INTEGRATIONS}/{row['id']}/check", headers=headers)
        detail = client.get(f"{INTEGRATIONS}/{row['id']}", headers=headers).get_json()
        assert detail["last_error"].startswith("Configuration check:")
    finally:
        _restore(row["id"], original)


def test_a_passing_check_clears_a_previous_error(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    row, original = _unconfigured(client, headers)
    try:
        client.post(f"{INTEGRATIONS}/{row['id']}/check", headers=headers)
        client.put(
            f"{INTEGRATIONS}/{row['id']}",
            headers=headers,
            json={"configuration": {name: "filled-in" for name in row["missing_settings"]}},
        )
        body = client.post(f"{INTEGRATIONS}/{row['id']}/check", headers=headers).get_json()

        assert body["configured"] is True
        detail = client.get(f"{INTEGRATIONS}/{row['id']}", headers=headers).get_json()
        assert detail["last_error"] is None
    finally:
        _restore(row["id"], original)
