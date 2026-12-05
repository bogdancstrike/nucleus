"""An AI chart: a described widget composed once into an OpenUI program.

The model writes the program with live `Query()` calls over the read tools
(`run_analysis`, `list_records`, `map_places`); the dashboard stores the
program, and every viewer's browser runs those queries as themselves each time
the widget is drawn. So the model is asked once, when the widget is described,
and the numbers stay today's — and never someone else's.
"""

from __future__ import annotations

import re
from typing import Any

from src.core import llm
from src.core.http.errors import ServiceUnavailableError, ValidationError
from src.services.ai import usage as ai
from src.services.ai.assistant.harness import OPENUI_DATA_PROMPT
from src.services.ai.tools import catalogue_text
from src.core.utils.cleaners import string_of

FEATURE_CHART = "widget-chart"
MAX_PROGRAM = 20000

PROMPT = """You compose ONE dashboard widget for Nucleus from the reader's description.
Reply with a single ```openui-lang block and nothing else. Read the data with Query() over the tools so the
numbers stay live; never write numbers yourself. The widget is small (about half a dashboard wide): prefer
one chart, or a row of up to 4 Kpis, or a short table — at most 6 components, no Dashboard, Form or FollowUps.

{openui}

Datasets and fields this reader may read:
{catalogue}"""

_FENCE = re.compile(r"```openui-lang\s*\n(.*?)(?:```|$)", re.S)


def extract_program(text: str) -> str:
    """The openui-lang program in a reply: the fenced block, or the reply itself when it is bare."""
    match = _FENCE.search(text or "")
    program = (match.group(1) if match else text or "").strip()
    if not re.search(r"^root\s*=", program, re.M):
        return ""
    return program[:MAX_PROGRAM]


def compose(session, body: dict[str, Any], *, principal) -> dict[str, Any]:
    """The program for a described widget, ready to store in its configuration."""
    prompt = string_of(body.get("prompt"), field="prompt").strip()[:500]
    if not prompt:
        raise ValidationError("Describe the chart, numbers or table you want.", details={"field": "prompt"})
    ai.guard(session, principal, FEATURE_CHART)
    system = PROMPT.format(openui=OPENUI_DATA_PROMPT, catalogue=catalogue_text(principal))
    try:
        result = llm.get_client().chat([{"role": "system", "content": system}, {"role": "user", "content": prompt}],
                                       max_tokens=1500, user=str(principal.user_id))
    except llm.LlmError as exc:
        ai.record_usage(session, principal, FEATURE_CHART, status="error")
        raise ServiceUnavailableError("The assistant could not compose that widget just now. Try again.") from exc
    ai.record_usage(session, principal, FEATURE_CHART, result.usage, model=result.model)
    program = extract_program(result.text)
    if not program:
        raise ValidationError("The assistant did not return a widget for that. Try describing it differently.",
                              details={"field": "prompt"})
    ai.audit(session, principal, resource_type="ai_widget", label="Composed an AI chart",
             metadata={"prompt": prompt[:200], "length": len(program)})
    return {"prompt": prompt, "program": program, "model": result.model}
