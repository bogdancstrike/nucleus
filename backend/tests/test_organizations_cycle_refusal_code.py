"""Organizations, departments and teams (§42): the shape of the company: organizations cycle refusal code."""

from __future__ import annotations

import pytest

from tests.organizations_support import (  # noqa: F401
    DEPARTMENTS,
    ORGS,
    _any_organization,
    _authenticate,
    _make_department,
    pytestmark,
)


def test_a_department_cannot_move_into_another_organization(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    listing = client.get(f"{ORGS}?page_size=5", headers=headers).get_json()
    if len(listing["items"]) < 2:
        pytest.skip("only one organization is seeded")

    first, second = listing["items"][0], listing["items"][1]
    mine = _make_department(client, headers, first["id"], name="Stays put")
    theirs = client.get(f"{ORGS}/{second['id']}", headers=headers).get_json()
    if not theirs["departments"]:
        pytest.skip("the second organization has no departments")

    answer = client.put(
        f"{DEPARTMENTS}/{mine['id']}",
        headers=headers,
        json={"parent_id": theirs["departments"][0]["id"]},
    )
    assert answer.status_code == 400
    assert "another organization" in answer.get_json()["message"]


def test_a_code_is_upper_cased_rather_than_refused(client, monkeypatch):
    """`eng` and `ENG` are the same code to everybody except a string
    comparison, and refusing one would enforce a rule nobody can see."""
    headers = _authenticate(monkeypatch)
    organization = _any_organization(client, headers)
    created = _make_department(client, headers, organization["id"], code="lower-1")
    assert created["code"] == "LOWER-1"


def test_two_departments_in_one_organization_cannot_share_a_code(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    organization = _any_organization(client, headers)
    first = _make_department(client, headers, organization["id"], code="DUPE1")

    answer = client.post(
        f"{ORGS}/{organization['id']}/departments",
        headers=headers,
        json={"name": "Second", "code": "dupe1"},
    )
    assert answer.status_code == 409
    assert first["code"] in answer.get_json()["details"]["code"]


@pytest.mark.parametrize("code", ["", "x", "has space", "-leading", "a" * 33])
def test_a_code_that_will_not_do_is_refused(client, monkeypatch, code):
    headers = _authenticate(monkeypatch)
    organization = _any_organization(client, headers)
    answer = client.post(
        f"{ORGS}/{organization['id']}/departments",
        headers=headers,
        json={"name": "Bad code", "code": code},
    )
    assert answer.status_code == 400


def test_a_department_can_be_renamed_and_moved_to_the_top(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    organization = _any_organization(client, headers)
    parent = _make_department(client, headers, organization["id"], name="Old parent")
    child = _make_department(
        client, headers, organization["id"], name="Was nested", parent_id=parent["id"]
    )

    answer = client.put(
        f"{DEPARTMENTS}/{child['id']}",
        headers=headers,
        json={"name": "Now a root", "parent_id": None},
    )
    assert answer.status_code == 200
    body = answer.get_json()
    assert body["name"] == "Now a root"
    assert body["parent_id"] is None
