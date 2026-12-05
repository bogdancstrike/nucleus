"""Telling a watch's recipients that it fired."""

from __future__ import annotations

from datetime import timezone
from uuid import UUID

from sqlalchemy import select

from src.core.utils.clock import now
from src.services.collaboration.automated_mail import next_message_ref


def _recipients(row) -> list[UUID]:
    ids: list[UUID] = []
    for raw in [row.owner_id, *(row.recipient_ids or [])]:
        if raw is None:
            continue
        value = raw if isinstance(raw, UUID) else UUID(str(raw))
        if value not in ids:
            ids.append(value)
    return ids


def _describe(row, anomaly) -> tuple[str, str]:
    kind = "spike" if anomaly.direction == "up" else "drop"
    at = anomaly.bucket_at.astimezone(timezone.utc)
    when = at.strftime("%d %b %H:00" if row.granularity == "hour" else "%d %b")
    title = f"{row.name}: unusual {kind}"
    body = (f"{_number(anomaly.value)} on {when} against an expected {_number(anomaly.expected)} "
            f"(z = {anomaly.zscore:+.1f}).")
    return title, body


def _number(value: float) -> str:
    return f"{value:,.0f}" if abs(value) >= 100 or float(value).is_integer() else f"{value:,.2f}"


def _notify(session, row, anomaly) -> None:
    from src.models.content import EmailMessage
    from src.models.identity import User
    from src.services.collaboration import notifications

    title, body = _describe(row, anomaly)
    people = _recipients(row)
    if "in_app" in (row.channels or ["in_app"]):
        for user_id in people:
            notifications.publish(
                session, user_id=user_id, category="ALERT", severity=anomaly.severity,
                title=title, body=body, link=f"/alerts/{row.id}?anomaly={anomaly.id}", icon="activity",
                resource_type="metric_watch", resource_id=str(row.id), group_key=f"anomaly:{row.id}",
                metadata={"anomaly_id": str(anomaly.id), "direction": anomaly.direction},
            )
    if "email" in (row.channels or []) and people:
        users = session.scalars(select(User).where(User.id.in_(people))).all()
        session.add(EmailMessage(
            message_ref=next_message_ref(session), subject=title[:300],
            from_name="Nucleus alerts", from_email="alerts@nucleus.local",
            to_recipients=[{"name": u.full_name, "email": u.email} for u in users],
            body_text=f"{body}\n\nOpen the alert: /alerts/{row.id}", preview=body[:400],
            folder="OUTBOX", is_read=True, priority="HIGH" if anomaly.severity == "CRITICAL" else "NORMAL",
            owner_id=row.owner_id, sent_at=now(),
        ))
        session.flush()
