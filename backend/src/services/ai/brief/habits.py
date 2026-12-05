"""How a person works: what they open most, which the brief uses to rank."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from sqlalchemy import func, select

from src.services.ai.brief.brief_items import Brief


def habits(brief: Brief) -> tuple[dict[str, Any], set[str]]:
    """The signals shown beside the brief, and the two areas lived in most."""
    from src.models.personal import RecentItem

    me, session = brief.me, brief.session
    visits = func.sum(RecentItem.visit_count)
    opened = session.execute(
        select(RecentItem.resource_type, visits)
        .where(RecentItem.user_id == me, RecentItem.visited_at > brief.moment - timedelta(days=30))
        .group_by(RecentItem.resource_type).order_by(visits.desc()).limit(5)
    ).all()
    top = session.scalars(
        select(RecentItem).where(RecentItem.user_id == me).order_by(RecentItem.visit_count.desc()).limit(5)
    ).all()
    signals = {
        "opens_most": [{"kind": kind, "visits": int(v or 0)} for kind, v in opened],
        "favourite_places": [{"label": r.label, "link": r.url, "visits": r.visit_count} for r in top],
    }
    return signals, {kind for kind, _ in opened[:2]}
