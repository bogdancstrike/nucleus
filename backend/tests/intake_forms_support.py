"""Shared fixtures and helpers for the intake forms tests."""

from __future__ import annotations

import re

import pytest

from src.config import Config
from tests.conftest import persona_claims


PREFIX = Config.API_PREFIX


FORMS = f"{PREFIX}/api/forms"


PUBLIC = f"{PREFIX}/public/forms"


FIELDS = [
    {"id": "intro", "type": "heading", "label": "About you"},
    {"id": "email", "type": "email", "label": "Your email", "required": True},
    {"id": "subject", "type": "text", "label": "What is wrong?", "required": True, "map_to": "subject"},
    {"id": "details", "type": "textarea", "label": "Details", "map_to": "description"},
    {"id": "area", "type": "select", "label": "Area", "options": ["Billing", "Access", "Other"]},
    {"id": "other", "type": "text", "label": "Which other area?", "required": True,
     "visible_when": {"field": "area", "equals": "Other"}},
    {"id": "tags", "type": "multiselect", "label": "Affected", "options": ["Web", "Mobile"]},
    {"id": "when", "type": "date", "label": "Since when"},
    {"id": "users", "type": "number", "label": "People affected"},
    {"id": "mood", "type": "rating", "label": "How bad is it?", "max": 5},
    {"id": "shot", "type": "file", "label": "Screenshot"},
]


@pytest.fixture()
def as_(monkeypatch):
    roles = {"admin": "administrator", "manager": "manager", "operator": "operator", "user": "user"}

    def claims(token):
        name = token.split("-", 1)[1]
        return persona_claims(name, roles[name], sid=f"form-{name}")

    monkeypatch.setattr("src.core.auth.tokens.verify_token", claims)
    return lambda name: {"Authorization": f"Bearer form-{name}"}


def _make(client, headers, **overrides):
    body = {"name": "Test support request", "target": "ticket", "fields": FIELDS,
            "settings": {"visibility": "PUBLIC", "captcha": True, "rate_limit_per_hour": 3,
                         "defaults": {"priority": "HIGH"}, "confirmation": "Got it."},
            **overrides}
    return client.post(FORMS, json=body, headers=headers)


def _answer(challenge):
    a, b = (int(n) for n in re.findall(r"\d+", challenge["question"]))
    return a + b
