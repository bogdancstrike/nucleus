"""What the viewer-role and AI fuzz passes found, each now refused."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from tests.personas import PREFIX, sign_in

pytestmark = pytest.mark.database


def _first(model, *where):
    from src.core.data.db import session_scope

    with session_scope() as session:
        row = session.scalars(select(model).where(*where).limit(1)).first()
        return None if row is None else (str(row.id), str(getattr(row, "owner_id", "") or ""))


def test_a_viewer_cannot_silence_an_anomaly_or_force_a_watch_to_notify(client, monkeypatch):
    from src.models.records_analytics import MetricAnomaly, MetricWatch

    watch = _first(MetricWatch, MetricWatch.deleted_at.is_(None))
    anomaly = _first(MetricAnomaly)
    if watch is None or anomaly is None:
        pytest.skip("no watches or anomalies seeded")
    viewer = sign_in(monkeypatch, "user")
    assert client.post(f"{PREFIX}/api/alerts/anomalies/{anomaly[0]}/acknowledge",
                       headers=viewer, json={}).status_code == 403
    assert client.post(f"{PREFIX}/api/alerts/watches/{watch[0]}/evaluate",
                       headers=viewer, json={}).status_code == 403
    # An alerts manager still can.
    admin = sign_in(monkeypatch, "admin")
    answer = client.post(f"{PREFIX}/api/alerts/anomalies/{anomaly[0]}/acknowledge", headers=admin, json={})
    assert answer.status_code == 200, answer.get_json()


@pytest.mark.parametrize(("path", "body"), [
    ("/api/assistant/conversations", {"title": {"a": 1}}),
    ("/api/assistant/conversations", {"title": "ok", "mode": "DATA", "sources": {"documents": [{"a": 1}]}}),
    ("/api/assistant/conversations", {"title": "ok", "mode": "DATA", "sources": {"records": "false"}}),
    ("/api/assistant/conversations", {"title": "ok", "mode": "DATA", "sources": {"collections": "x"}}),
    ("/api/assistant/filters", {"question": [1]}),
    ("/api/assistant/page-help", {"question": {"a": 1}}),
])
def test_assistant_inputs_of_the_wrong_type_are_refused(client, monkeypatch, path, body):
    answer = client.post(f"{PREFIX}{path}", headers=sign_in(monkeypatch, "user"), json=body)
    assert answer.status_code == 400, (body, answer.status_code, answer.get_json())


def test_a_message_that_is_not_text_is_refused_before_the_model(client, monkeypatch):
    headers = sign_in(monkeypatch, "user")
    made = client.post(f"{PREFIX}/api/assistant/conversations", headers=headers, json={"title": "Types"})
    assert made.status_code == 201, made.get_json()
    conversation = made.get_json()["id"]
    try:
        answer = client.post(f"{PREFIX}/api/assistant/conversations/{conversation}/messages",
                             headers=headers, json={"content": {"a": 1}})
        assert answer.status_code == 400, answer.get_data(as_text=True)[:300]
    finally:
        client.delete(f"{PREFIX}/api/assistant/conversations/{conversation}", headers=headers)


def test_the_text_and_flag_cleaners():
    from src.core.utils.cleaners import string_of
    from src.core.utils.value_cleaners import flag_of
    from src.core.http.errors import ValidationError

    assert string_of(None, field="f") == "" and string_of("a", field="f") == "a"
    assert flag_of(None, field="f", default=True) is True and flag_of(False, field="f") is False
    for call in (lambda: string_of(1, field="f"), lambda: flag_of("false", field="f")):
        with pytest.raises(ValidationError):
            call()
