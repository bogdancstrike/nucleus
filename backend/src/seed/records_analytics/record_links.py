"""Seeding links between records."""

from __future__ import annotations

import random
from datetime import timedelta

from sqlalchemy import func, select

from src.core.utils.clock import now
from src.seed.records_analytics.drop_notifications import DEMO_PASSWORD, SEED, _persona


def _links(session) -> int:
    from werkzeug.security import generate_password_hash

    from src.models.personal import Dashboard
    from src.models.records_analytics import DashboardLink

    if session.scalar(select(func.count()).select_from(DashboardLink)):
        return 0
    admin = _persona(session, "admin")
    if admin is None:
        return 0
    dashboard = session.scalars(
        select(Dashboard).where(Dashboard.owner_id == admin.id, Dashboard.deleted_at.is_(None))
        .order_by(Dashboard.created_at)
    ).first()
    if dashboard is None:
        return 0
    rng = random.Random(SEED + 3)
    open_link = DashboardLink(
        dashboard_id=dashboard.id, token=f"demo-{rng.getrandbits(96):024x}", label="Board pack (open)",
        created_by_id=admin.id, view_count=37, password_version=0, allow_embed=True,
        allowed_origins=["https://intranet.nucleus.example"], last_viewed_at=now() - timedelta(hours=3),
        expires_at=now() + timedelta(days=30),
    )
    locked = DashboardLink(
        dashboard_id=dashboard.id, token=f"demo-{rng.getrandbits(96):024x}", label="Investors (password)",
        created_by_id=admin.id, view_count=9, password_version=1,
        password_hash=generate_password_hash(DEMO_PASSWORD), allow_embed=False,
        last_viewed_at=now() - timedelta(days=1, hours=5), expires_at=now() + timedelta(days=14),
    )
    session.add_all([open_link, locked])
    session.flush()
    return 2
