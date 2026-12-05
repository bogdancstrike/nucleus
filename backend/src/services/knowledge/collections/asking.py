"""Answering a question from retrieved passages, with citations."""

from __future__ import annotations

from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import select

from src.core.utils.clock import iso, now
from src.core.http.errors import ValidationError
from src.core.utils.pagination import parse_uuid
from src.services.ai import usage as ai
from src.services.knowledge.collections.access import (
    FEATURE,
    HISTORY_TURNS,
    MAX_QUESTION,
    USE_PERMISSION,
    _collection,
)
from src.services.knowledge.collections.retrieval import search
from src.services.knowledge.collections.citations import _extractive, _strip_markers, cite
from src.core.utils.cleaners import string_of

SYSTEM_PROMPT = """You answer questions using ONLY the numbered sources provided from the user's documents.
Rules:
- Cite every claim with the source number in square brackets, like [1] or [2][3], right after the claim.
- Use only the sources; never invent facts, numbers, names or dates. If the sources do not contain the answer,
  say plainly that the documents do not say, and do not cite anything.
- Be concise: a short paragraph or a few bullet points. Use Markdown for lists and emphasis only.
- Quote exact figures, deadlines and names as written in the sources."""


def ask(session, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Answer one question from one collection (or every visible one)."""
    from src.core import llm
    from src.models.content.knowledge import KnowledgeCollection, KnowledgeQuestion

    principal.require(USE_PERMISSION)
    payload = payload if isinstance(payload, dict) else {}
    question = string_of(payload.get("question"), field="question").strip()
    if not question:
        raise ValidationError("Ask a question.", details={"field": "question"})
    if len(question) > MAX_QUESTION:
        raise ValidationError(f"A question is at most {MAX_QUESTION} characters.")
    collection, scope = _scope(session, payload, principal)
    thread_id = _thread(payload.get("thread_id"))
    # The shared per-user limit on AI calls, before any work (§41–46).
    ai.guard(session, principal, FEATURE)

    history = session.scalars(
        select(KnowledgeQuestion)
        .where(KnowledgeQuestion.thread_id == thread_id, KnowledgeQuestion.user_id == principal.user_id,
               KnowledgeQuestion.collection_id == collection.id)
        .order_by(KnowledgeQuestion.created_at.desc())
        .limit(HISTORY_TURNS)
    ).all()[::-1]

    # Follow-ups ("and the deadline?") retrieve better with the last question.
    lookup = f"{history[-1].question}\n{question}" if history else question
    sources = search(session, scope, lookup)

    client = llm.get_client()
    status, model, usage = "ANSWERED", getattr(client, "model", ""), None
    if not sources:
        answer, citations, status = (
            "I could not find anything about that in this collection's documents. "
            "Try other words, or add the document that covers it.", [], "NO_ANSWER")
    elif getattr(client, "is_fake", False) and not getattr(client, "script", None):
        answer, citations = _extractive(sources)
    else:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        for turn in history:
            messages.append({"role": "user", "content": turn.question})
            messages.append({"role": "assistant", "content": _strip_markers(turn.answer or "")})
        messages.append({"role": "user", "content": _prompt(question, sources)})
        try:
            result = client.chat(messages, user=str(principal.user_id), max_tokens=1500)
        except llm.LlmError as exc:
            ai.record_usage(session, principal, FEATURE, status="error")
            session.commit()  # the attempt counts toward the limit even though this request fails
            raise ai.unavailable(exc) from exc
        model, usage = result.model or model, result.usage.to_dict()
        answer, citations = cite(result.text, sources)
        if not citations:
            status = "NO_ANSWER"
        ai.record_usage(session, principal, FEATURE, result.usage, model=model)

    row = KnowledgeQuestion(collection_id=collection.id, user_id=principal.user_id, thread_id=thread_id,
                            question=question, answer=answer, citations=citations, status=status,
                            model=model or None, usage=usage)
    session.add(row)
    session.execute(
        KnowledgeCollection.__table__.update()
        .where(KnowledgeCollection.id == collection.id)
        .values(last_asked_at=now())
    )
    session.flush()
    return {**serialize_question(row), "collection_ids": [str(ident) for ident in scope]}


def _scope(session, payload: dict[str, Any], principal) -> tuple[Any, list[UUID]]:
    """The thread's collection and every collection the question is asked across.

    `collection_ids` is the whole scope; each must be one the reader can see
    (the same 404 as for one collection). The thread stays with
    `collection_id`, or with the first of the scope when only that is sent.
    """
    raw = payload.get("collection_ids")
    if raw is None:
        collection = _collection(session, payload.get("collection_id"), principal)
        return collection, [collection.id]
    if not isinstance(raw, list) or not raw or len(raw) > 20:
        raise ValidationError("collection_ids must list 1 to 20 collections.", details={"field": "collection_ids"})
    rows = [_collection(session, ident, principal) for ident in raw]
    collection = _collection(session, payload["collection_id"], principal) if payload.get("collection_id") else rows[0]
    scope = list(dict.fromkeys([collection.id, *(row.id for row in rows)]))
    return collection, scope


def _thread(value: Any) -> UUID:
    if value in (None, ""):
        return uuid4()
    return parse_uuid(value, field="thread_id")


def _prompt(question: str, sources: list[dict[str, Any]]) -> str:
    blocks = []
    for source in sources:
        where = source["file_name"] + (f", page {source['page']}" if source["page"] else "")
        heading = f" — {source['heading']}" if source["heading"] else ""
        blocks.append(f"[{source['n']}] ({where}{heading})\n{source['text']}")
    return "Sources:\n\n" + "\n\n".join(blocks) + f"\n\nQuestion: {question}"


def serialize_question(row) -> dict[str, Any]:
    return {
        "id": str(row.id),
        "collection_id": str(row.collection_id),
        "collection_ids": [str(row.collection_id)],
        "thread_id": str(row.thread_id),
        "question": row.question,
        "answer": row.answer or "",
        "citations": list(row.citations or []),
        "status": row.status,
        "model": row.model,
        "usage": row.usage,
        "created_at": iso(row.created_at),
    }
