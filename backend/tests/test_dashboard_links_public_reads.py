"""Public and embeddable dashboard links (§25), with expiry and passwords: dashboard links public reads."""

from __future__ import annotations

from uuid import uuid4

import pytest
from sqlalchemy import select

from src.services.analytics import dashboard_links as service

pytestmark = pytest.mark.database


def test_the_owner_principal_reads_and_nothing_else():
    from sqlalchemy import select

    from src.core.data.db import session_scope
    from src.core.http.errors import ApiError
    from src.models.identity import User

    with session_scope() as session:
        admin = session.scalars(select(User).where(User.username == "admin")).first()
        principal = service._owner_principal(session, admin.id)
        assert principal.permissions <= service.READ_ONLY
        assert principal.can("records.view")
        with pytest.raises(ApiError):
            service._owner_principal(session, uuid4())
