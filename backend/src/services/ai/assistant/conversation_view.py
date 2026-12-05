"""One conversation as the page reads it: its messages and its context meter; compacting it on demand."""

from __future__ import annotations

from typing import Any

from src.services.ai import usage as ai
from src.services.ai.assistant.compaction import compact
from src.services.ai.assistant.conversations import _own
from src.services.ai.assistant.harness import context_of, settings_of
from src.services.ai.assistant.prompting import system_prompt
from src.services.ai.assistant.serializers import conversation_dict


def _context(session, row, messages: list, principal) -> dict[str, Any]:
    settings = settings_of(session, principal)
    return context_of(messages, settings, system_prompt(session, row, settings, principal))


def get_conversation(session, conversation_id, *, principal) -> dict[str, Any]:
    """One conversation with its messages, and how full its context is."""
    principal.require(ai.AI_PERMISSION)
    row = _own(session, conversation_id, principal)
    messages = list(row.messages)
    return {**conversation_dict(row, messages=messages), "context": _context(session, row, messages, principal)}


def conversation_context(session, conversation_id, *, principal) -> dict[str, Any]:
    """Only the meter, for `GET …/conversations/<id>/context`."""
    principal.require(ai.AI_PERMISSION)
    row = _own(session, conversation_id, principal)
    return _context(session, row, list(row.messages), principal)


def compact_now(session, conversation_id, *, principal) -> dict[str, Any]:
    """Summarise the conversation's older messages now, whatever the budget says."""
    ai.guard(session, principal, "chat")
    row = _own(session, conversation_id, principal)
    compact(session, row, list(row.messages), settings_of(session, principal), principal=principal, force=True)
    session.expire(row, ["messages"])
    return get_conversation(session, conversation_id, principal=principal)
