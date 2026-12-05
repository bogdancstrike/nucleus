"""A dashboard briefing: what the widgets beside it show, said in a few lines.

The facts come from the reader's browser — the numbers its own widgets drew,
each read through the endpoint that owns it under the reader's permissions —
so the briefing can say nothing the reader could not already see. A dashboard
shared with somebody who sees less is briefed on what *they* see.

Identical facts for one person answer from a short in-process cache, so
redrawing a dashboard (or several tabs on it) does not ask the model again.
"""

from __future__ import annotations

import hashlib
import json
import time
from typing import Any

from src.core import llm
from src.core.utils.clock import iso, now
from src.core.http.errors import ValidationError
from src.services.ai import usage as ai
from src.core.utils.value_cleaners import flag_of

FEATURE_BRIEF = "widget-brief"
MAX_FACTS = 24
MAX_ROWS = 20
TTL_SECONDS = 6 * 3600
_CACHE: dict[str, tuple[float, dict[str, Any]]] = {}

PROMPT = """You read a dashboard for {name} and say what it shows. Today is {today}.
Below, as JSON, is what each widget on the dashboard "{title}" currently draws.
Answer in Markdown: one bold sentence with the main takeaway, then 3 to 5 short bullets on what stands out
(the largest and smallest, concentration, anything unusual or worth acting on), then one line starting
"Worth a look:" naming the widget to open next. Use only the numbers in the input — never invent data.{focus}"""


def _text(value: Any, limit: int) -> str:
    return str(value or "").strip()[:limit]


def _number(value: Any) -> float | None:
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def clean_facts(raw: Any) -> list[dict[str, Any]]:
    """The widgets' facts, bounded: a title, what it is, and a few labelled numbers each."""
    if not isinstance(raw, list) or not raw:
        raise ValidationError("A briefing needs the widgets' facts.", details={"field": "facts"})
    facts = []
    for item in raw[:MAX_FACTS]:
        if not isinstance(item, dict):
            continue
        rows = []
        for row in (item.get("rows") if isinstance(item.get("rows"), list) else [])[:MAX_ROWS]:
            if isinstance(row, dict):
                values = row.get("values") if isinstance(row.get("values"), dict) else {}
                rows.append({"label": _text(row.get("label"), 80),
                             "values": {_text(k, 40): _number(v) for k, v in list(values.items())[:4]}})
        facts.append({"title": _text(item.get("title"), 120), "kind": _text(item.get("kind"), 24),
                      "description": _text(item.get("description"), 300), "total": _number(item.get("total")),
                      "rows": rows})
    if not facts:
        raise ValidationError("A briefing needs the widgets' facts.", details={"field": "facts"})
    return facts


def _fallback(facts: list[dict[str, Any]]) -> str:
    """Said without the model: each widget's largest figure, plainly."""
    lines = []
    for fact in facts:
        rows = [r for r in fact["rows"] if any(v is not None for v in r["values"].values())]
        if rows:
            top = max(rows, key=lambda r: next((v for v in r["values"].values() if v is not None), 0))
            value = next(v for v in top["values"].values() if v is not None)
            lines.append(f"- **{fact['title'] or fact['kind']}**: {top['label']} leads with {value:,.0f}.")
        elif fact["total"] is not None:
            lines.append(f"- **{fact['title'] or fact['kind']}**: {fact['total']:,.0f}.")
    return "\n".join(lines[:6]) or "The widgets on this dashboard have no numbers to read yet."


def brief(session, body: dict[str, Any], *, principal) -> dict[str, Any]:
    """The briefing for these facts, from the cache when the same person sent the same facts lately."""
    facts = clean_facts(body.get("facts"))
    title, focus = _text(body.get("title"), 120), _text(body.get("focus"), 300)
    refresh = flag_of(body.get("refresh"), field="refresh")
    key = hashlib.sha256(json.dumps([str(principal.user_id), title, focus, facts], sort_keys=True,
                                    default=str).encode()).hexdigest()
    cached = _CACHE.get(key)
    if cached and not refresh and time.monotonic() - cached[0] < TTL_SECONDS:
        return {**cached[1], "cached": True}

    ai.guard(session, principal, FEATURE_BRIEF)
    text, source, model = "", "fallback", None
    system = PROMPT.format(name=principal.full_name, today=now().strftime("%A %d %B"), title=title or "Dashboard",
                           focus=f"\nThe reader cares most about: {focus}" if focus else "")
    try:
        result = llm.get_client().chat([{"role": "system", "content": system},
                                        {"role": "user", "content": json.dumps(facts, default=str)}],
                                       max_tokens=600, user=str(principal.user_id))
        ai.record_usage(session, principal, FEATURE_BRIEF, result.usage, model=result.model)
        text, source, model = (result.text or "").strip()[:4000], "ai", result.model
    except llm.LlmError:
        ai.record_usage(session, principal, FEATURE_BRIEF, status="error")
    if not text:
        text, source = _fallback(facts), "fallback"
    answer = {"text": text, "source": source, "model": model, "widgets": len(facts), "generated_at": iso(now())}
    _CACHE[key] = (time.monotonic(), answer)
    if len(_CACHE) > 500:
        _CACHE.pop(next(iter(_CACHE)))
    return {**answer, "cached": False}
