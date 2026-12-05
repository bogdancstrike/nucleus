"""System settings and feature flags (§11, §27): settings feature flags flag."""

from __future__ import annotations

from tests.settings_support import (  # noqa: F401
    FLAGS,
    _authenticate,
    pytestmark,
)


def test_every_flag_says_whether_it_is_on_for_this_reader(client, monkeypatch):
    """"It is enabled but I do not have it" is the commonest question a flag
    screen gets."""
    headers = _authenticate(monkeypatch)
    answer = client.get(FLAGS, headers=headers).get_json()

    assert answer["items"], "the seed writes flags"
    for item in answer["items"]:
        assert isinstance(item["on_for_me"], bool)
        # A flag that is off is off for everybody, whatever its rollout says.
        if not item["enabled"]:
            assert item["on_for_me"] is False


def test_a_flag_is_created_off_whatever_was_asked_for(client, monkeypatch):
    """One that arrived enabled would ship whatever it guards at the moment it
    was created, which is the opposite of what a flag is for."""
    headers = _authenticate(monkeypatch)
    created = client.post(
        FLAGS,
        json={"key": "settings-test-flag", "name": "Settings test flag", "enabled": True},
        headers=headers,
    )
    assert created.status_code == 201, created.get_data(as_text=True)
    body = created.get_json()
    assert body["enabled"] is False
    assert body["rollout_percentage"] == 0
    assert body["on_for_me"] is False

    assert client.delete(f"{FLAGS}/settings-test-flag", headers=headers).status_code == 200


def test_two_flags_cannot_share_a_key(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    client.post(FLAGS, json={"key": "dup-test", "name": "First"}, headers=headers)
    try:
        again = client.post(FLAGS, json={"key": "dup-test", "name": "Second"}, headers=headers)
        assert again.status_code == 409
    finally:
        client.delete(f"{FLAGS}/dup-test", headers=headers)


def test_a_live_flag_cannot_be_deleted(client, monkeypatch):
    """Removing a flag something is reading turns a guarded feature into an
    unguarded one, and the person who deletes it is rarely the person who
    finds out."""
    headers = _authenticate(monkeypatch)
    client.post(FLAGS, json={"key": "live-test", "name": "Live test"}, headers=headers)
    try:
        client.put(f"{FLAGS}/live-test", json={"enabled": True}, headers=headers)
        response = client.delete(f"{FLAGS}/live-test", headers=headers)
        assert response.status_code == 409
        assert "Turn it off first" in response.get_json()["message"]

        client.put(f"{FLAGS}/live-test", json={"enabled": False}, headers=headers)
        assert client.delete(f"{FLAGS}/live-test", headers=headers).status_code == 200
    except Exception:
        client.put(f"{FLAGS}/live-test", json={"enabled": False}, headers=headers)
        client.delete(f"{FLAGS}/live-test", headers=headers)
        raise


def test_a_rollout_is_a_percentage_and_says_so(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    client.post(FLAGS, json={"key": "pct-test", "name": "Percentage test"}, headers=headers)
    try:
        for value in (-1, 101, "half"):
            response = client.put(
                f"{FLAGS}/pct-test", json={"rollout_percentage": value}, headers=headers
            )
            assert response.status_code == 400, value
    finally:
        client.delete(f"{FLAGS}/pct-test", headers=headers)


def test_last_toggled_moves_only_when_the_switch_does(client, monkeypatch):
    """So "last toggled" answers "when did this change" rather than "when was
    this row last written"."""
    headers = _authenticate(monkeypatch)
    client.post(FLAGS, json={"key": "toggle-test", "name": "Toggle test"}, headers=headers)
    try:
        first = client.put(
            f"{FLAGS}/toggle-test", json={"enabled": True}, headers=headers
        ).get_json()
        assert first["last_toggled_at"] is not None

        # A write that does not move the switch leaves the stamp alone.
        again = client.put(
            f"{FLAGS}/toggle-test",
            json={"enabled": True, "description": "Still on."},
            headers=headers,
        ).get_json()
        assert again["last_toggled_at"] == first["last_toggled_at"]
    finally:
        client.put(f"{FLAGS}/toggle-test", json={"enabled": False}, headers=headers)
        client.delete(f"{FLAGS}/toggle-test", headers=headers)
