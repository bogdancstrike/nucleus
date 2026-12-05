"""Which Data-mode tools the reader has on: the list behind the assistant's tool switches.

Switching one off is the `assistant.tools_off` preference (`PATCH /me/preferences`);
a turn then leaves that tool out of the definitions it sends the model.
"""

from __future__ import annotations

from typing import Any

from src.services.ai import usage as ai
from src.services.ai.assistant.harness import settings_of


def tools(session, *, principal) -> list[dict[str, Any]]:
    """Every Data-mode tool, labelled and described, and whether this reader has it on."""
    from src.services.ai import tools as assistant_tools
    from src.services.ai.tools.tool_names import TOOL_LABELS

    principal.require(ai.AI_PERMISSION)
    off = set(settings_of(session, principal).get("tools_off") or [])
    described = {tool["function"]["name"]: tool["function"]["description"]
                 for tool in [*assistant_tools.record_definitions(principal), assistant_tools.DOCUMENT_TOOL]}
    return [{"name": name, "label": label, "description": described.get(name, ""), "enabled": name not in off}
            for name, label in TOOL_LABELS.items()]
