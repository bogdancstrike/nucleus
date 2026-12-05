"""Intake forms: a designed form, answered in public, becomes a real ticket: intake forms publishing."""

from __future__ import annotations

import pytest

from tests.intake_forms_support import FORMS, PUBLIC, _answer, _make, as_  # noqa: F401

pytestmark = pytest.mark.database


def test_publishing_needs_the_records_required_fields_mapped(client, as_):
    response = _make(client, as_("manager"), slug="test-unmapped", status="PUBLISHED",
                     fields=[{"id": "email", "type": "email", "label": "Email"}])
    assert response.status_code == 400 and response.json["details"]["missing"] == ["subject"]


@pytest.mark.parametrize("change", [
    {"name": ""},
    {"target": "invoice"},
    {"slug": "No Spaces!"},
    {"fields": "all"},
    {"fields": [{"id": "a", "type": "hologram", "label": "A"}]},
    {"fields": [{"id": "a", "type": "text", "label": ""}]},
    {"fields": [{"id": "a", "type": "text", "label": "A"}, {"id": "a", "type": "text", "label": "B"}]},
    {"fields": [{"id": "a", "type": "select", "label": "A", "options": []}]},
    {"fields": [{"id": "a", "type": "text", "label": "A", "map_to": "reference"}]},
    {"fields": [{"id": "a", "type": "text", "label": "A", "map_to": "subject"},
                {"id": "b", "type": "text", "label": "B", "map_to": "subject"}]},
    {"fields": [{"id": "a", "type": "text", "label": "A", "visible_when": {"field": "b", "equals": "x"}}]},
    {"settings": {"visibility": "SECRET"}},
    {"settings": {"rate_limit_per_hour": "lots"}},
    {"settings": {"defaults": "none"}},
    {"status": "ARCHIVED"},
    {"fields": [None]},
])
def test_a_form_that_cannot_work_is_refused(client, as_, change):
    assert _make(client, as_("manager"), **change).status_code == 400, change


def test_designing_is_forms_manage_and_slugs_are_unique(client, as_):
    assert _make(client, as_("operator")).status_code == 403
    first = _make(client, as_("manager"), slug="test-unique")
    assert _make(client, as_("manager"), slug="test-unique").status_code == 409
    detail = client.get(f"{FORMS}/{first.json['id']}", headers=as_("operator")).json
    assert detail["settings"]["rate_limit_per_hour"] == 3
    assert client.delete(f"{FORMS}/{first.json['id']}", headers=as_("manager")).json["removed"] is True
    assert client.get(f"{FORMS}/{first.json['id']}", headers=as_("manager")).status_code == 404
    assert client.get(f"{PUBLIC}/nothing-here").status_code == 404


def test_a_closed_form_says_so(client, as_):
    form = _make(client, as_("manager"), slug="test-closed", status="CLOSED").json
    page = client.get(f"{PUBLIC}/test-closed").json
    assert page["open"] is False
    assert client.post(f"{PUBLIC}/test-closed/submit", json={"answers": {}}).status_code == 409
    assert form["status"] == "CLOSED"


def test_expired_and_malformed_challenges_are_refused():
    from src.core.http.errors import ValidationError
    from src.services.decisions import forms

    with pytest.raises(ValidationError):
        forms._check_challenge("x", "garbage", "3")
    with pytest.raises(ValidationError):
        forms._check_challenge("x", "1.abc", "3")
    token = forms.challenge("x")
    with pytest.raises(ValidationError):
        forms._check_challenge("y", token["token"], "0")


def test_a_solved_challenge_is_good_for_one_submission(client, as_):
    from src.core.data import cache

    if cache.client() is None:
        pytest.skip("needs Redis to remember spent challenges")
    _make(client, as_("manager"), slug="test-replay", status="PUBLISHED")
    page = client.get(f"{PUBLIC}/test-replay").json
    body = {"answers": {"email": "a@b.co", "subject": "Hello"}, "captcha_token": page["challenge"]["token"],
            "captcha_answer": _answer(page["challenge"])}
    assert client.post(f"{PUBLIC}/test-replay/submit", json=body).status_code == 201
    again = client.post(f"{PUBLIC}/test-replay/submit", json=body)
    assert again.status_code == 400 and "already answered" in again.json["message"]
