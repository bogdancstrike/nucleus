"""Work planning demo data: sprints with history, epics, a timeline worth reading (§18)."""

from __future__ import annotations

from src.core.utils.facade import lazy

__getattr__, __dir__, __all__ = lazy(__name__, {
    "templates": ("POINTS", "EPICS", "STORIES", "BUGS", "MILESTONES", "BLOCKERS", "TEMPLATES", "RECURRING"),
    "dates": ("SEED", "_at", "_day", "_fill_dates", "_fill_ages"),
    "history": ("_Maker", "_recount", "_history"),
    "plan": ("_plan",),
    "assembly": ("populate",),
})
