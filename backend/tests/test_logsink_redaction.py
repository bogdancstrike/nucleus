"""Request logs keep the route, not the credentials that ride in some URLs."""

from __future__ import annotations

from src.core.runtime.logsink.redaction import redact_path, redact_query


def test_share_and_webhook_tokens_are_cut_to_a_stub():
    assert redact_path("/platform/public/dashboards/2WeLabcdefgh/unlock") == "/platform/public/dashboards/2WeL…/unlock"
    assert redact_path("/platform/public/automations/hooks/sEcReTtOkEn") == "/platform/public/automations/hooks/sEcR…"
    assert redact_path("/platform/api/records/ticket") == "/platform/api/records/ticket"


def test_credential_parameters_lose_their_values():
    assert redact_query("key=files/a.txt&expires=1&signature=abc123") == "key=files/a.txt&expires=1&signature=…"
    assert redact_query("token=t&page=2") == "token=…&page=2"
    assert redact_query("") == ""
    assert redact_query("flag") == "flag"


def test_the_logged_row_is_redacted(app):
    from src.core.runtime.logsink.describing import _describe

    with app.test_request_context("/platform/public/dashboards/LongSecretToken/view?signature=zzz"):
        row = _describe(200)
    assert "LongSecretToken" not in row["message"] and "LongSecretToken" not in row["context"]["path"]
    assert "zzz" not in (row["context"]["query"] or "")
