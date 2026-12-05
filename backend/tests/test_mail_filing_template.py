"""The mailbox (§14–§16): mail filing template."""

from __future__ import annotations

from tests.mail_support import (  # noqa: F401
    TEMPLATES,
    THREADS,
    _authenticate,
    _compose,
    _inbox_thread,
    pytestmark,
)


def test_labelling_in_bulk_adds_without_replacing(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    thread = _inbox_thread(client, headers, subject="Mail test — labelled")
    before = set(thread["labels"])

    client.post(
        f"{THREADS}/bulk",
        json={"ids": [thread["id"]], "action": "LABEL", "label": "Mail test"},
        headers=headers,
    )
    opened = client.get(f"{THREADS}/{thread['id']}?peek=1", headers=headers).get_json()
    assert before | {"Mail test"} == set(opened["labels"])

    client.post(
        f"{THREADS}/bulk",
        json={"ids": [thread["id"]], "action": "UNLABEL", "label": "Mail test"},
        headers=headers,
    )
    again = client.get(f"{THREADS}/{thread['id']}?peek=1", headers=headers).get_json()
    assert set(again["labels"]) == before


def test_the_composer_can_read_templates_without_being_an_administrator(
    client, monkeypatch
):
    """Somebody with a mailbox should be able to *use* a template without
    being able to edit one (§11, §16)."""
    headers = _authenticate(monkeypatch, "operator", "operator")
    answer = client.get(TEMPLATES, headers=headers)
    assert answer.status_code == 200
    assert answer.get_json()["total"] > 0


def test_a_template_is_filled_on_the_server_and_says_what_is_missing(
    client, monkeypatch
):
    """So the composer can warn before somebody sends "Dear {{ name }}"."""
    headers = _authenticate(monkeypatch)
    catalogue = client.get(TEMPLATES, headers=headers).get_json()
    template = next(
        (item for item in catalogue["items"] if item["variables"]), catalogue["items"][0]
    )

    filled = client.post(
        TEMPLATES,
        json={"code": template["code"], "variables": {}},
        headers=headers,
    ).get_json()
    assert filled["code"] == template["code"]

    if template["variables"]:
        name = template["variables"][0]
        supplied = client.post(
            TEMPLATES,
            json={"code": template["code"], "variables": {name: "Nucleus"}},
            headers=headers,
        ).get_json()
        assert name not in supplied["unfilled"]


def test_a_template_that_does_not_exist_is_refused(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    response = client.post(TEMPLATES, json={"code": "no-such-thing"}, headers=headers)
    assert response.status_code == 404


def test_composing_from_a_template_fills_what_was_left_blank(client, monkeypatch):
    """And never overwrites what somebody typed — a template that replaced an
    edited subject is a template nobody picks twice."""
    headers = _authenticate(monkeypatch)
    catalogue = client.get(TEMPLATES, headers=headers).get_json()
    template = catalogue["items"][0]

    thread = _compose(
        client, headers, subject="", body="", template=template["code"],
        to=["someone@example.com"],
    )
    assert thread["messages"][0]["subject"], "the template supplied the subject"

    kept = _compose(
        client, headers, subject="Mail test — mine", body="",
        template=template["code"], to=["someone@example.com"],
    )
    assert kept["messages"][0]["subject"] == "Mail test — mine"
