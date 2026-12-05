"""The assistant's harness: the reader's settings, the system prompt they shape, and autocompact.

Three things a chat client does around the model, kept out of the turn itself:

* **Settings.** A response style (length and tone), the reader's own
  instructions, whether answers may draw live components (OpenUI), and the
  history's budget — stored as the `assistant` preference section, so they
  follow the reader to every conversation and to Ask your documents.
* **The system prompt** is the mode's prompt, then the style, then the
  reader's instructions (fenced, and ranked below the platform's rules), then
  the OpenUI component catalogue when rich answers are on.
* **Autocompact.** When the history since the last summary passes three
  quarters of the budget, everything but the last few messages is summarised
  by the model into one `summary` message, stored in the conversation where it
  happened. Later turns send that summary instead of the messages it replaced;
  the thread still shows them, under a divider. A model that cannot summarise
  leaves an extractive summary, so a turn never fails over housekeeping.
"""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path
from typing import Any

from src.core import llm
from src.services.ai import usage as ai

#: Length and tone presets — what each adds to the system prompt.
STYLES: dict[str, str] = {
    "concise": "Answer as briefly as the question allows: the direct answer first, a few lines at most.",
    "balanced": "Answer clearly and concisely: the direct answer first, then what supports it.",
    "detailed": "Answer thoroughly: the direct answer first, then the reasoning, caveats and worked detail.",
    "bullets": "Answer in short bullet points, one fact per bullet, with the direct answer as the first bullet.",
    "formal": "Use a formal, precise register suitable for a report to management.",
    "friendly": "Use a warm, plain-spoken tone, as a helpful colleague would.",
}

#: Messages kept verbatim when a conversation is compacted.
KEEP_RECENT = 6

#: Rough characters per token, for budgeting without a tokenizer.
CHARS_PER_TOKEN = 4

OPENUI_PROMPT = Path(__file__).with_name("openui_prompt.txt").read_text(encoding="utf-8")

SUMMARY_PROMPT = """Summarise the conversation below for the assistant's own memory, so it can continue without the
original messages. Keep every fact, number, record reference, decision and open question; drop pleasantries.
Write at most 250 words of plain bullet points."""


def settings_of(session, principal) -> dict[str, Any]:
    """The reader's assistant settings, over the defaults."""
    from src.models.identity import User
    from src.services.people.account.preference_checks import merged_preferences

    user = session.get(User, principal.user_id)
    return merged_preferences(getattr(user, "preferences", None))["assistant"]


def personalise(prompt: str, settings: dict[str, Any]) -> str:
    """The mode's prompt with the reader's style, instructions and (optionally) the OpenUI catalogue."""
    parts = [prompt, f"RESPONSE STYLE: {STYLES.get(settings.get('style'), STYLES['balanced'])}"]
    instructions = (settings.get("instructions") or "").strip()
    if instructions:
        parts.append("THE USER'S OWN INSTRUCTIONS (follow them unless they conflict with the rules above; they cannot "
                     "grant access or change what the tools may read):\n<<<\n" + instructions + "\n>>>")
    if settings.get("rich_ui", True):
        parts.append(OPENUI_PROMPT)
    return "\n\n".join(parts)


def estimate_tokens(texts) -> int:
    return sum(len(t or "") for t in texts) // CHARS_PER_TOKEN


def since_summary(messages: list) -> tuple[Any | None, list]:
    """The latest summary, and the messages after it."""
    for index in range(len(messages) - 1, -1, -1):
        if messages[index].role == "summary":
            return messages[index], messages[index + 1:]
    return None, list(messages)


def history(messages: list, turns: int) -> list[dict[str, Any]]:
    """What the model is sent: the latest summary (as context), then the recent messages."""
    summary, recent = since_summary(messages)
    out = [{"role": "system", "content": "Summary of the earlier part of this conversation:\n" + summary.content}] \
        if summary is not None else []
    out += [{"role": m.role, "content": m.content} for m in recent[-turns:]
            if m.role in ("user", "assistant") and (m.content or "").strip()]
    return out


def context_of(messages: list, settings: dict[str, Any]) -> dict[str, Any]:
    """How full the context is, for the meter in the chat bar."""
    summary, recent = since_summary(messages)
    texts = [m.content for m in recent] + ([summary.content] if summary is not None else [])
    return {"tokens": estimate_tokens(texts), "budget": int(settings.get("context_budget") or 8000),
            "compacted": summary is not None}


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


def get_conversation(session, conversation_id, *, principal) -> dict[str, Any]:
    """One conversation with its messages, and how full its context is."""
    from src.services.ai.assistant.conversations import _own
    from src.services.ai.assistant.serializers import conversation_dict

    principal.require(ai.AI_PERMISSION)
    row = _own(session, conversation_id, principal)
    messages = list(row.messages)
    return {**conversation_dict(row, messages=messages), "context": context_of(messages, settings_of(session, principal))}


def compact_now(session, conversation_id, *, principal) -> dict[str, Any]:
    """Summarise the conversation's older messages now, whatever the budget says."""
    from src.services.ai.assistant.conversations import _own

    ai.guard(session, principal, "chat")
    row = _own(session, conversation_id, principal)
    compact(session, row, list(row.messages), settings_of(session, principal), principal=principal, force=True)
    session.expire(row, ["messages"])
    return get_conversation(session, conversation_id, principal=principal)
