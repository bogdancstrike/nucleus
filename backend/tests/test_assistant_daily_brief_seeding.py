"""The AI assistant (§41–46): conversations, streamed turns, Data-mode tools,: assistant daily brief seeding."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from tests.assistant_support import (  # noqa: F401
    _fake_model,
    _principal,
)


@pytest.mark.database
def test_the_seed_is_idempotent_and_cites_real_records():
    from src.core.data.db import session_scope
    from src.models.assistant import AssistantConversation
    from src.seed import assistant as seed

    admin = _principal()
    with session_scope() as session:
        seed.seed(session)
        row = session.scalars(select(AssistantConversation).where(
            AssistantConversation.user_id == admin.user_id,
            AssistantConversation.title == "Release note for the November update")).one()
        session.delete(row)
    with session_scope() as session:
        assert seed.seed(session) == {"conversations": 1, "messages": 2}
        assert seed.seed(session) == {"conversations": 0, "messages": 0}
        data = session.scalars(select(AssistantConversation).where(
            AssistantConversation.user_id == admin.user_id, AssistantConversation.mode == "data")).first()
        cited = [c for m in data.messages for c in (m.citations or [])]
        assert cited and all(c["path"].startswith(("/tickets/", "/tasks/")) for c in cited)
    with session_scope() as session:
        seed.seed_safely(session)
