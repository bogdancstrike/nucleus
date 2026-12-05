"""Autocompact: summarising a long conversation's older messages into one stored summary.

When the history since the last summary passes three quarters of the reader's
budget (or when asked), everything but the last few messages is summarised by
the model into a `summary` message stored where it happened. Later turns send
that summary in their place (`harness.history`). A model that cannot
summarise leaves an extractive summary, so a turn never fails over housekeeping.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from src.core import llm
from src.services.ai import usage as ai
from src.services.ai.assistant.harness import KEEP_RECENT, estimate_tokens, get_conversation, settings_of, since_summary

SUMMARY_PROMPT = """Summarise the conversation below for the assistant's own memory, so it can continue without the
original messages. Keep every fact, number, record reference, decision and open question; drop pleasantries.
Write at most 250 words of plain bullet points."""


def compact(session, convo, messages: list, settings: dict[str, Any], *, principal, force: bool = False) -> list:
    """Summarise older messages when the history is over budget (or when asked); returns the new message list."""
    from src.models.assistant import AssistantMessage

    summary, recent = since_summary(messages)
    budget = int(settings.get("context_budget") or 8000)
    over = estimate_tokens([m.content for m in recent]) > budget * 3 // 4
    if not (force or (settings.get("autocompact", True) and over)):
        return messages
    older = [m for m in recent[:-KEEP_RECENT] if m.role in ("user", "assistant")]
    if not older:
        return messages
    text = _summarise(session, ([f"(earlier summary) {summary.content}"] if summary is not None else [])
                      + [f"{m.role}: {m.content}" for m in older], principal)
    row = AssistantMessage(conversation_id=convo.id, role="summary", content=text, mode=convo.mode, status="complete",
                           steps=[{"name": "compact", "arguments": {"messages": len(older)},
                                   "summary": f"Summarised {len(older)} earlier messages"}],
                           created_at=older[-1].created_at + timedelta(microseconds=1))
    session.add(row)
    session.flush()
    return sorted([*messages, row], key=lambda m: m.created_at)


def _summarise(session, lines: list[str], principal) -> str:
    transcript = "\n\n".join(lines)[-24000:]
    try:
        result = llm.get_client().chat([{"role": "system", "content": SUMMARY_PROMPT},
                                        {"role": "user", "content": transcript}], user=str(principal.user_id))
        ai.record_usage(session, principal, "chat-compact", result.usage, model=result.model)
        if (result.text or "").strip():
            return result.text.strip()[:4000]
    except Exception:  # noqa: BLE001 - housekeeping must never fail the turn
        ai.record_usage(session, principal, "chat-compact", status="error")
    return "\n".join(f"- {line[:200]}" for line in lines[-20:])[:4000]


def compact_now(session, conversation_id, *, principal) -> dict[str, Any]:
    """Summarise the conversation's older messages now, whatever the budget says."""
    from src.services.ai.assistant.conversations import _own

    ai.guard(session, principal, "chat")
    row = _own(session, conversation_id, principal)
    compact(session, row, list(row.messages), settings_of(session, principal), principal=principal, force=True)
    session.expire(row, ["messages"])
    return get_conversation(session, conversation_id, principal=principal)
