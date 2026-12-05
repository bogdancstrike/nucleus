"""API clients and their credentials (§25): machines that call the platform: api clients secret shown caller."""

from __future__ import annotations

from tests.api_clients_support import (  # noqa: F401
    CLIENTS,
    _authenticate,
    _make,
    pytestmark,
)


def test_the_catalogue_offers_only_what_the_caller_may_grant(client, monkeypatch):
    """Offering the whole catalogue and refusing half of it on save would be a
    form that produces an error on purpose."""
    headers = _authenticate(monkeypatch)
    answer = client.get(f"{CLIENTS}/catalogue", headers=headers).get_json()
    # An administrator holds everything, so nothing is withheld — and the
    # field is present either way so the page can say so.
    assert answer["withheld_scopes"] == []
    assert len(answer["scopes"]) > 10
    assert all(item["label"] for item in answer["scopes"])


def test_editing_scopes_is_bounded_the_same_way(client, monkeypatch):
    """The ceiling has to be on the *edit* too, or it is a ceiling somebody
    steps over on their second request."""
    headers = _authenticate(monkeypatch)
    made = _make(client, headers, name="Edited scopes")

    answer = client.put(
        f"{CLIENTS}/{made['id']}", headers=headers, json={"scopes": ["not.a.permission"]}
    )
    assert answer.status_code == 400
