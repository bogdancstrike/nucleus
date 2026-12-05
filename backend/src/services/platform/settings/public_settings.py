"""Settings the SPA reads before anything else, served with `/meta/app`.

Only switches that are safe to show to anyone: `/meta/app` is unauthenticated,
so nothing secret, and nothing that says more about the installation than a
browser could see by trying.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.models.platform import SystemSetting
from src.services.platform.settings.values import _raw

EXTERNAL_MEDIA = "ai.external_media"


def flag(session, key: str, default: bool) -> bool:
    """A yes/no setting as an administrator left it, or its shipped default when it has no row yet."""
    row = session.scalar(select(SystemSetting).where(SystemSetting.key == key))
    value = _raw(row.value) if row is not None else None
    return value if isinstance(value, bool) else default


def public_settings() -> dict[str, Any]:
    """The public switches, read in their own session; defaults if the database cannot answer.

    `/meta/app` is what the SPA needs to *start*, so a database outage must not
    turn it into an error page — the defaults are the shipped behaviour.
    """
    from sqlalchemy.exc import SQLAlchemyError

    from src.core.data.db import session_scope

    try:
        with session_scope() as session:
            return {"external_media": flag(session, EXTERNAL_MEDIA, True)}
    except SQLAlchemyError:
        return {"external_media": True}
