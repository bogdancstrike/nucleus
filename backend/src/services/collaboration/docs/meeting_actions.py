"""Turning a meeting note into a task, or a summary."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import ConflictError, NotFoundError, ValidationError
from src.services.collaboration.docs.blocks import EDIT, VIEW, plain_text
from src.services.collaboration.docs.links import add_link
from src.services.collaboration.docs.page_view import _page, page


def create_task(session, page_id: Any, payload: dict[str, Any], *, principal) -> dict[str, Any]:
    """Turn one action item into a real task, and remember which."""
    from src.services.records import writes as record_writes

    principal.require(EDIT)
    row = _page(session, page_id)
    block_id = str((payload or {}).get("block_id") or "")
    blocks = [dict(block) for block in row.blocks or []]
    block = next((item for item in blocks if item.get("id") == block_id), None)
    if block is None or block.get("kind") != "action":
        raise NotFoundError("That action item does not exist.", details={"block_id": block_id})
    if block.get("task_id"):
        raise ConflictError("That action item is already a task.", details={"task_id": block["task_id"]})
    if not str(block.get("text") or "").strip():
        raise ValidationError("An action item needs words before it can be a task.", details={"field": "text"})

    values: dict[str, Any] = {
        "title": str(block["text"]).strip()[:240],
        "description": f"From the page “{row.title}”.",
        "status": "NEW",
        "priority": "NORMAL",
    }
    if block.get("assignee_id"):
        values["assignee_id"] = block["assignee_id"]
    if block.get("due_date"):
        values["due_date"] = block["due_date"]
    task = record_writes.create(session, "task", values, principal=principal)

    block["task_id"] = task["id"]
    row.blocks = blocks
    session.flush()
    add_link(session, row.id, {"resource_type": "task", "resource_id": task["id"]},
             principal=principal, source="ACTION")
    return page(session, row.id, principal=principal)


def summarise(session, page_id: Any, *, principal) -> dict[str, Any]:
    """An AI summary of the page — for meeting notes, the minutes in brief."""
    from src.core import llm
    from src.services.ai import usage as ai

    principal.require(VIEW)
    row = _page(session, page_id)
    ai.guard(session, principal, "docs_summary")
    text = plain_text(row.title, list(row.blocks or []))
    if len(text.strip()) < 20:
        raise ValidationError("There is not enough on this page to summarise yet.")
    messages = [
        {"role": "system", "content": (
            "You summarise workplace documents and meeting notes. Reply with 2-4 short sentences "
            "of plain prose, then, if there are any, a line 'Actions:' followed by one action per "
            "line as '- who: what'. No headings, no preamble."
        )},
        {"role": "user", "content": f"Title: {row.title}\n\n{text[:12000]}"},
    ]
    try:
        result = llm.get_client().chat(messages, max_tokens=400, user=str(principal.user_id))
    except llm.LlmError as exc:
        ai.record_usage(session, principal, "docs_summary", status="error")
        raise ai.unavailable(exc) from exc
    ai.record_usage(session, principal, "docs_summary", result.usage, model=getattr(result, "model", None))
    ai.audit(session, principal, resource_type="doc_page", resource_id=row.id,
             label=f"summarised {row.title}")
    return {"summary": (result.text or "").strip(), "page_id": str(row.id)}
