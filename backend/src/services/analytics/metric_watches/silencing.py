"""Silencing a watch for a while, or until further notice."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from src.core import audit
from src.core.utils.clock import now
from src.core.http.errors import ValidationError
from src.services.analytics.metric_watches.detection import MANAGE
from src.services.analytics.metric_watches.rows import _load, _watch_dict
from src.core.utils.cleaners import string_of
from src.core.utils.value_cleaners import flag_of


def silence(session, watch_id: Any, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Snooze for a while, mute until unmuted, or clear both."""
    principal.require(MANAGE)
    row = _load(session, watch_id)
    if not isinstance(payload, dict):
        raise ValidationError("The request must be a JSON object.")
    before = {"muted": bool(row.muted), "snoozed_until": row.snoozed_until}
    if payload.get("clear"):
        row.muted = False
        row.snoozed_until = None
    if "muted" in payload:
        row.muted = flag_of(payload.get("muted"), field="muted")
    if payload.get("hours") not in (None, ""):
        try:
            hours = float(payload["hours"])
        except (TypeError, ValueError) as exc:
            raise ValidationError("hours must be a number.", details={"field": "hours"}) from exc
        if not 0 < hours <= 24 * 90:
            raise ValidationError("A snooze lasts between a moment and 90 days.", details={"field": "hours"})
        row.snoozed_until = now() + timedelta(hours=hours)
    elif payload.get("until"):
        try:
            until = datetime.fromisoformat(string_of(payload["until"], field="until").replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValidationError("until must be a timestamp.", details={"field": "until"}) from exc
        if until.tzinfo is None:
            until = until.replace(tzinfo=timezone.utc)
        if until <= now():
            raise ValidationError("A snooze has to end in the future.", details={"field": "until"})
        row.snoozed_until = until
    session.flush()
    audit.record(session, action="CONFIGURATION_CHANGE", resource_type="metric_watch", resource_id=row.id,
                 resource_label=row.name, principal=principal, before=before,
                 after={"muted": bool(row.muted), "snoozed_until": row.snoozed_until},
                 message=f"silenced the watch {row.name}" if (row.muted or row.snoozed_until)
                 else f"unsilenced the watch {row.name}")
    return _watch_dict(row, principal)
