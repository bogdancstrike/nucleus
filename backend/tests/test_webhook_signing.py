"""Outbound automation webhooks are signed when a key is configured."""

from __future__ import annotations

import uuid
from types import SimpleNamespace

import pytest

from src.services.automation.workflows import signing


def test_a_signature_verifies_and_a_tampered_or_stale_one_does_not():
    body = b'{"a": 1}'
    header = signing.signature("k", body, at=1_000)
    assert header.startswith("t=1000,v1=")
    assert signing.verify("k", body, header, at=1_010)
    assert not signing.verify("k", body + b" ", header, at=1_010)
    assert not signing.verify("other", body, header, at=1_010)
    assert not signing.verify("k", body, header, at=5_000)
    assert not signing.verify("k", body, "t=abc,v1=00", at=1_000)


def _send(monkeypatch, key_value):
    from src.core.http import outbound
    from src.core.runtime import features
    from src.services.automation.workflows import webhook
    from tests.patching import patch_package

    patch_package(monkeypatch, features, "job_allowed", lambda _key: True)
    monkeypatch.setattr(signing, "signing_key", lambda _session: key_value)
    sent = {}

    def fake_post(url, body, *, timeout, headers):
        sent.update(url=url, body=body, headers=headers)
        return 204

    monkeypatch.setattr(outbound, "post_json", fake_post)
    rule = SimpleNamespace(id=uuid.uuid4(), name="Rule", severity="INFO", resource_type="ticket")
    match = SimpleNamespace(id="1", label="T-1", path="/tickets/1")
    outcome = webhook._webhook(None, rule=rule, match=match, config={"url": "https://example.com/hook"})
    assert outcome == "POST 204"
    return sent


def test_a_configured_key_signs_the_exact_body_sent(monkeypatch):
    sent = _send(monkeypatch, "whsec_live")
    header = sent["headers"][signing.HEADER]
    assert signing.verify("whsec_live", sent["body"], header)


def test_no_key_means_no_signature_header(monkeypatch):
    assert signing.HEADER not in _send(monkeypatch, None)["headers"]


@pytest.mark.database
def test_the_shipped_placeholder_and_an_empty_value_do_not_count_as_a_key(app, monkeypatch):
    from sqlalchemy import select

    from src.core.data.db import session_scope
    from src.models.platform import SystemSetting

    with session_scope() as session:
        row = session.scalar(select(SystemSetting).where(SystemSetting.key == signing.SETTING_KEY))
        if row is None:
            pytest.skip("setting not seeded")
        original = dict(row.value or {})
        try:
            for value, expected in ((signing.PLACEHOLDER, None), ("  ", None), (5, None), (" s3cret ", "s3cret")):
                row.value = {**original, "value": value}
                session.flush()
                assert signing.signing_key(session) == expected
        finally:
            row.value = original
