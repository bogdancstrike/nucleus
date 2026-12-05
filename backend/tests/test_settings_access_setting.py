"""System settings and feature flags (§11, §27): settings access setting."""

from __future__ import annotations

from sqlalchemy import select

from src.core.data.db import session_scope
from tests.settings_support import (  # noqa: F401
    SETTINGS,
    _authenticate,
    _restore,
    pytestmark,
)


def test_the_default_is_carried_beside_the_value_and_reset_is_a_button(
    client, monkeypatch
):
    """Knowing what a setting was *shipped* as is the difference between
    "somebody chose this" and "this is how it comes"."""
    headers = _authenticate(monkeypatch)
    try:
        changed = client.put(
            f"{SETTINGS}/notifications.digest_hour", json={"value": 21}, headers=headers
        ).get_json()
        assert changed["value"] == 21
        assert changed["default"] == 7
        assert changed["changed"] is True

        reset = client.put(
            f"{SETTINGS}/notifications.digest_hour", json={"reset": True}, headers=headers
        ).get_json()
        assert reset["value"] == 7
        assert reset["changed"] is False
    finally:
        _restore("notifications.digest_hour")


def test_the_screen_counts_what_differs_from_what_the_platform_ships_with(
    client, monkeypatch
):
    headers = _authenticate(monkeypatch)
    answer = client.get(SETTINGS, headers=headers).get_json()
    counted = sum(
        1 for group in answer["groups"] for item in group["items"] if item["changed"]
    )
    assert answer["changed"] == counted


def test_a_setting_that_does_not_exist_is_a_404_naming_the_key(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    response = client.put(f"{SETTINGS}/no.such.setting", json={"value": 1}, headers=headers)
    assert response.status_code == 404
    assert response.get_json()["details"]["key"] == "no.such.setting"


def test_changing_a_setting_is_audited_and_names_the_setting(client, monkeypatch):
    """A bulk write of a configuration document audits as "the settings
    changed", which is the least useful thing an audit trail can say."""
    headers = _authenticate(monkeypatch)
    try:
        client.put(f"{SETTINGS}/limits.max_upload_mb", json={"value": 50}, headers=headers)

        from src.models.platform import AuditLog

        with session_scope() as session:
            entry = session.scalars(
                select(AuditLog)
                .where(
                    AuditLog.resource_type == "system_setting",
                    AuditLog.action == "SETTING_CHANGE",
                )
                .order_by(AuditLog.occurred_at.desc())
            ).first()
        assert entry is not None
        assert entry.resource_label == "Maximum upload size"
        assert entry.state_after["value"] == 50
    finally:
        _restore("limits.max_upload_mb")
