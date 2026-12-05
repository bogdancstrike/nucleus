"""Request values of the wrong type are a 400 at the endpoints that used to coerce them.

`str({"a": 1})` was saved as a title and `bool("false")` read as on. Each
endpoint here now answers 400 naming the field, and still takes the right type.
"""

from __future__ import annotations

import pytest

from tests.insights_support import API, SPEC, _as, fake_ai  # noqa: F401 - fixture
from tests.personas import PREFIX

pytestmark = pytest.mark.database


def _field(answer) -> str:
    assert answer.status_code == 400, answer.get_json()
    return answer.get_json()["details"]["field"]


def test_an_insight_title_object_or_pinned_string_is_refused(client, monkeypatch, fake_ai):  # noqa: F811
    headers = _as(monkeypatch)
    assert _field(client.post(API, json={"question": {"q": 1}, "spec": SPEC}, headers=headers)) == "question"
    assert _field(client.post(API, json={"question": "q", "spec": SPEC, "pinned": "false"}, headers=headers)) == "pinned"
    saved = client.post(API, json={"question": "q", "spec": SPEC}, headers=headers).get_json()
    url = f"{API}/{saved['id']}"
    assert _field(client.put(url, json={"title": {"a": 1}}, headers=headers)) == "title"
    assert _field(client.put(url, json={"pinned": "false"}, headers=headers)) == "pinned"
    assert client.put(url, json={"pinned": False, "title": "Kept"}, headers=headers).get_json()["title"] == "Kept"
    assert _field(client.post(f"{API}/generate", json={"question": ["q"]}, headers=headers)) == "question"


def test_ai_widget_and_assistant_switches_must_be_booleans(client, monkeypatch, fake_ai):  # noqa: F811
    headers = _as(monkeypatch)
    base = f"{PREFIX}/api/assistant"
    assert _field(client.post(f"{base}/widgets/program", json={"prompt": {"p": 1}}, headers=headers)) == "prompt"
    assert _field(client.post(f"{base}/widgets/brief", json={"facts": [{"kind": "kpi", "title": "Orders", "total": 3}], "refresh": "yes"},
                              headers=headers)) == "refresh"
    convo = client.post(f"{base}/conversations", json={}, headers=headers).get_json()
    assert _field(client.post(f"{base}/conversations/{convo['id']}/messages", json={"regenerate": "false"},
                              headers=headers)) == "regenerate"


def test_explorer_facets_and_form_field_text_are_typed(client, monkeypatch):
    headers = _as(monkeypatch)
    query = {"resource_type": "task", "facets": "true"}
    assert _field(client.post(f"{PREFIX}/api/explorer/query", json=query, headers=headers)) == "facets"
    form = {"name": "Typed form", "target": "ticket",
            "fields": [{"id": "subject", "type": "text", "label": {"en": "Subject"}, "map_to": "subject"}]}
    assert _field(client.post(f"{PREFIX}/api/forms", json=form, headers=headers)) == "label"


def test_a_report_document_block_text_must_be_text(client, monkeypatch):
    headers = _as(monkeypatch)
    blocks = [{"kind": "TEXT", "text": ["not", "text"]}]
    answer = client.post(f"{PREFIX}/api/report-documents", json={"name": "Typed", "blocks": blocks}, headers=headers)
    assert _field(answer) == "text"
