"""The daily brief's raw material: what is open, due and new.

`gather` asks every source in `SOURCES` for its items, then ranks them a little
higher where they fall in an area this person works in most. To add a kind of
item to the brief, write a source in `work_sources` or `inbox_sources` and list
it in `SOURCES`; nothing else changes.
"""

from __future__ import annotations

from typing import Any

from src.core.utils.clock import now
from src.services.ai.brief.brief_items import Brief
from src.services.ai.brief.habits import habits
from src.services.ai.brief.inbox_sources import mail, mentions, notifications
from src.services.ai.brief.work_sources import acknowledgements, invitations, sla, tasks

#: In no particular order: the brief is sorted by score afterwards.
SOURCES = (acknowledgements, sla, tasks, invitations, mentions, mail, notifications)

#: Which area of the product each item key belongs to, for the habit bonus.
_AREA = {"overdue": "task", "due_soon": "task", "approvals": "task", "sla": "ticket",
         "mail": "mail", "invitations": "calendar"}


def gather(session, principal) -> dict[str, Any]:
    """Everything waiting on this person, and how they usually work."""
    brief = Brief(session=session, principal=principal, moment=now())
    for source in SOURCES:
        source(brief)
    signals, lived = habits(brief)
    # Personalise the rules too: work in an area they live in ranks a little higher.
    for item in brief.items:
        area = _AREA.get(item["key"])
        if area and any(area in (kind or "") for kind in lived):
            item["score"] += 5
    brief.items.sort(key=lambda item: -item["score"])
    return {"items": brief.items, "signals": signals}
