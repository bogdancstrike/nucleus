"""Exports that exist as things rather than as responses (§30): exports downloading export."""

from __future__ import annotations

from src.core.data.db import session_scope
from tests.exports_support import (  # noqa: F401
    EXPORTS,
    RESOURCE,
    _authenticate,
    _discard,
    _queue,
    pytestmark,
)


def test_the_listing_is_mine_and_only_mine(client, monkeypatch):
    headers = _authenticate(monkeypatch, "analyst", "analyst")
    body = _queue(client, headers).get_json()

    try:
        mine = client.get(EXPORTS, headers=headers).get_json()
        assert body["id"] in [row["id"] for row in mine["items"]]

        other = _authenticate(monkeypatch, "manager", "manager")
        theirs = client.get(EXPORTS, headers=other).get_json()
        assert body["id"] not in [row["id"] for row in theirs["items"]]
    finally:
        headers = _authenticate(monkeypatch, "analyst", "analyst")
        _discard(client, headers, body["id"])


def test_an_administrator_cannot_download_somebody_elses_export(client, monkeypatch):
    headers = _authenticate(monkeypatch, "analyst", "analyst")
    body = _queue(client, headers).get_json()

    try:
        admin = _authenticate(monkeypatch, "admin", "administrator")
        answer = client.get(f"{EXPORTS}/{body['id']}/download", headers=admin)
        # 404 rather than 403, deliberately: a "that is somebody else's" reply
        # is a way to confirm a reference exists. And an administrator who
        # needs the data can run the query in their own name, which leaves an
        # audit entry that a download of this row would not.
        assert answer.status_code == 404
        assert client.get(f"{EXPORTS}/{body['id']}", headers=admin).status_code == 404
    finally:
        headers = _authenticate(monkeypatch, "analyst", "analyst")
        _discard(client, headers, body["id"])


def test_a_role_without_the_export_privilege_is_refused(client, monkeypatch):
    headers = _authenticate(monkeypatch, "user", "viewer")
    for method, url in (
        ("get", EXPORTS),
        ("get", f"{EXPORTS}/catalogue"),
    ):
        assert getattr(client, method)(url, headers=headers).status_code == 403
    assert client.post(EXPORTS, json={"resource_type": RESOURCE}, headers=headers).status_code == 403


def test_a_dataset_the_requester_cannot_read_cannot_be_exported(client, monkeypatch):
    # The export privilege is not a way around a dataset's own permission: the
    # plan is authorised against the resource before anything is queued.
    headers = _authenticate(monkeypatch, "analyst", "analyst")
    answer = client.post(EXPORTS, json={"resource_type": "user"}, headers=headers)
    assert answer.status_code in (400, 403)


def test_the_catalogue_offers_only_datasets_the_reader_may_see(client, monkeypatch):
    headers = _authenticate(monkeypatch, "analyst", "analyst")
    body = client.get(f"{EXPORTS}/catalogue", headers=headers).get_json()
    offered = {entry["key"] for entry in body["datasets"]}

    assert RESOURCE in offered
    from src.services.records import explorer

    with session_scope():
        for key, resource in explorer.resources().items():
            if key in offered:
                continue
            # Anything withheld is withheld because of its own permission, not
            # arbitrarily — a picker offering a dataset whose export 403s is a
            # picker that wastes somebody's time.
            assert resource.permission != "records.view", key
