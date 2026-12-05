"""Notification categories, icons and severities, and the kinds of security event."""

from __future__ import annotations

from src.core import vocabulary
from src.core.vocabulary import weighted


NOTIFICATION_CATEGORIES = vocabulary.NOTIFICATION_CATEGORY


#: One icon per category, keyed by the vocabulary so a category added there
#: without an icon fails *here* rather than raising a `KeyError` in the middle
#: of a seed run — which is what happened when `ALERT` was added.
NOTIFICATION_ICONS: dict[str, str] = {
    "MENTION": "at",
    "ASSIGNMENT": "user-check",
    "APPROVAL": "check-circle",
    "ALERT": "bell",
    "SYSTEM": "settings",
    "SECURITY": "shield",
    "REPORT": "bar-chart",
}


NOTIFICATION_SEVERITIES = weighted(vocabulary.NOTIFICATION_SEVERITY, (0.72, 0.2, 0.08))


SECURITY_EVENT_KINDS: tuple[tuple[str, str, str], ...] = (
    ("NEW_DEVICE_SIGN_IN", "INFO", "Sign-in from a new device"),
    ("PASSWORD_CHANGED", "INFO", "Password changed"),
    ("MFA_ENABLED", "INFO", "Two-factor authentication enabled"),
    ("MFA_DISABLED", "WARNING", "Two-factor authentication disabled"),
    ("FAILED_LOGIN_BURST", "WARNING", "Several failed sign-in attempts"),
    ("PERMISSION_ESCALATION", "WARNING", "Role changed to a higher privilege"),
    ("SESSION_REVOKED", "INFO", "Session revoked by an administrator"),
    ("IMPOSSIBLE_TRAVEL", "CRITICAL", "Sign-ins from distant locations in a short window"),
    ("API_KEY_CREATED", "INFO", "API credential created"),
    ("API_KEY_REVOKED", "WARNING", "API credential revoked"),
)


assert set(NOTIFICATION_ICONS) == set(vocabulary.NOTIFICATION_CATEGORY), (
    "every notification category needs an icon: "
    f"{sorted(set(vocabulary.NOTIFICATION_CATEGORY) - set(NOTIFICATION_ICONS))} missing"
)


#: Asserted against the vocabulary rather than trusted: a severity spelled
#: only here is one `/settings/security` cannot colour (§41).
assert {severity for _kind, severity, _title in SECURITY_EVENT_KINDS} <= set(
    vocabulary.SECURITY_SEVERITY
), "a seeded security event has a severity the vocabulary does not declare"
