"""Configuration the API refuses to run with, and request bodies it refuses to read."""

from __future__ import annotations

import pytest

from src.core.runtime.startup_guards import DEFAULT_SECRET_KEY, refuse_unsafe_configuration
from src.config import Config


@pytest.mark.parametrize("environment", ["production", "staging"])
@pytest.mark.parametrize("secret", [DEFAULT_SECRET_KEY, "", "short"])
def test_a_deployment_will_not_start_with_the_published_secret(monkeypatch, environment, secret):
    monkeypatch.setattr(Config, "ENVIRONMENT", environment)
    monkeypatch.setattr(Config, "SECRET_KEY", secret)
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        refuse_unsafe_configuration()


def test_a_laptop_and_a_real_secret_are_both_fine(monkeypatch):
    monkeypatch.setattr(Config, "ENVIRONMENT", "local")
    monkeypatch.setattr(Config, "SECRET_KEY", DEFAULT_SECRET_KEY)
    refuse_unsafe_configuration()
    monkeypatch.setattr(Config, "ENVIRONMENT", "production")
    monkeypatch.setattr(Config, "SECRET_KEY", "x" * 48)
    refuse_unsafe_configuration()


@pytest.mark.database
def test_a_body_over_the_limit_is_refused_unread(app, client, monkeypatch):
    from tests.personas import PREFIX, sign_in

    headers = sign_in(monkeypatch, "manager")
    limit = app.config["MAX_CONTENT_LENGTH"]
    assert limit == Config.MAX_REQUEST_MB * 1024 * 1024
    answer = client.post(f"{PREFIX}/api/announcements", headers={**headers, "Content-Type": "application/json"},
                         data=b"{" + b" " * (limit + 10) + b"}")
    assert answer.status_code == 413


@pytest.mark.database
@pytest.mark.parametrize("raw", [b'{"size_bytes": 1e400}', b'{"size_bytes": NaN}', b'{"size_bytes": Infinity}',
                                 b'{"name": "a.txt", "size_bytes": "abc"}'])
def test_a_number_that_is_not_one_is_a_400(client, monkeypatch, raw):
    from tests.personas import PREFIX, sign_in

    headers = sign_in(monkeypatch, "operator")
    answer = client.post(f"{PREFIX}/api/files", headers={**headers, "Content-Type": "application/json"}, data=raw)
    assert answer.status_code == 400, answer.get_data(as_text=True)


def test_ordinary_floats_still_parse(app):
    assert app.json.loads('{"a": 1.5, "b": -2e3}') == {"a": 1.5, "b": -2000.0}
