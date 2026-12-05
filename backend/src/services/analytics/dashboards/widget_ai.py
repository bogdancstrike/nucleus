"""An AI widget's configuration: the few texts each AI kind reads.

Kept apart from the module options because these are long texts (a focus, a
description, an OpenUI program) rather than flags and ids, and because adding
one needs the assistant's permission.
"""

from __future__ import annotations

from typing import Any

from src.core.http.errors import ValidationError

#: What each AI kind may be told, and how long each text may be.
AI_OPTIONS: dict[str, dict[str, int]] = {
    "AI_BRIEF": {"focus": 300},
    "AI_CHART": {"prompt": 500, "program": 20000},
    "AI_ASK": {"prompt": 300},
}


def clean_ai_config(config: dict[str, Any], *, kind: str, principal) -> dict[str, Any]:
    """Keep the texts the kind reads, trimmed; refuse an AI widget from someone without the assistant."""
    if not principal.can("ai.use"):
        raise ValidationError("AI widgets need the assistant, which your role cannot use.",
                              details={"kind": kind, "permission": "ai.use"})
    if config.get("entity"):
        raise ValidationError("An AI widget names no dataset.", details={"kind": kind})
    out: dict[str, Any] = {}
    for key, limit in AI_OPTIONS[kind].items():
        value = config.get(key)
        if isinstance(value, str) and value.strip():
            out[key] = value.strip()[:limit]
    return out
