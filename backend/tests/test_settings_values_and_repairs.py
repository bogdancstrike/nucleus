"""System settings: how a sent value is typed, how the list filters, and the seed's settings repair (§11)."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from sqlalchemy import select

from src.config.env import _int
from src.core.data.db import session_scope
from src.core.http.errors import ValidationError
from src.services.platform.settings import system_settings
from src.services.platform.settings.values import _coerced, _raw
from tests.personas import principal


def _row(kind, **options):
    return SimpleNamespace(value_type=kind, label="Setting", options=options)


def test_a_whole_number_setting_refuses_text_and_respects_its_bounds():
    with pytest.raises(ValidationError, match="whole number"):
        _coerced(_row("integer"), "twelve")
    assert _coerced(_row("duration", minimum=1, maximum=90), " 30 ") == 30


def test_a_choice_json_and_text_setting_each_keep_their_own_shape():
    assert _coerced(_row("choice", choices=["a", "b"]), "a") == "a"
    assert _coerced(_row("json"), {"k": 1}) == {"k": 1}
    with pytest.raises(ValidationError, match="JSON object or list"):
        _coerced(_row("json"), "{}")
    assert _coerced(_row("string"), "Nucleus") == "Nucleus"
    with pytest.raises(ValidationError, match="4000 characters"):
        _coerced(_row("string"), "x" * 4001)


def test_a_bare_stored_value_reads_as_itself():
    assert _raw({"value": 3}) == 3
    assert _raw("bare") == "bare"


def test_a_malformed_integer_in_the_environment_falls_back_to_the_default(monkeypatch):
    monkeypatch.setenv("NUCLEUS_TEST_INT", "lots")
    assert _int("NUCLEUS_TEST_INT", 7) == 7


@pytest.mark.database
def test_the_settings_list_filters_by_category_and_search_and_an_empty_write_is_refused(app):
    admin = principal(app, "admin")
    with session_scope() as session:
        answer = system_settings.settings(session, {"category": "security", "q": "timeout"}, principal=admin)
        assert [group["key"] for group in answer["groups"]] == ["security"]
        assert answer["total"] >= 1 and all(
            "timeout" in (item["key"] + item["label"] + (item.get("description") or "")).lower()
            for item in answer["groups"][0]["items"])
        with pytest.raises(ValidationError, match="Send a value"):
            system_settings.update_setting(session, "app.name", {}, principal=admin)


@pytest.mark.database
def test_the_settings_repair_adds_a_missing_row_and_resets_a_value_its_declaration_refuses():
    from src.models.platform import SystemSetting
    from src.seed.runner.repairs.settings import sync_settings

    with session_scope() as session:
        session.delete(session.scalar(select(SystemSetting).where(SystemSetting.key == "app.name")))
        limit = session.scalar(select(SystemSetting).where(SystemSetting.key == "security.max_failed_logins"))
        limit.value, limit.label = {"value": "five"}, "Old label"
        timeout = session.scalar(select(SystemSetting).where(SystemSetting.key == "security.password_min_length"))
        timeout.value = {"value": -1}
        session.flush()
        counts = sync_settings(session)
        assert counts["added"] >= 1 and counts["reset"] >= 2 and counts["updated"] >= 2
        assert limit.value == {"value": 5} and limit.label == "Failed sign-in limit"
        assert session.scalar(select(SystemSetting).where(SystemSetting.key == "app.name")) is not None
