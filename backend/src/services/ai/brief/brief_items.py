"""The shape every brief source writes into: one `Brief`, items added to it."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from src.core.utils.clock import iso

FEATURE = "brief"


MAX_ITEMS = 5


@dataclass
class Brief:
    """One person's brief while it is being gathered."""

    session: Any
    principal: Any
    moment: datetime
    items: list[dict[str, Any]] = field(default_factory=list)

    @property
    def me(self):
        return self.principal.user_id

    def add(self, key: str, count: int, title: str, link: str, score: int,
            examples: list[dict] | None = None, due: Any = None) -> None:
        """One line of the brief — only if there is something to say."""
        if count > 0:
            self.items.append({"key": key, "count": int(count), "title": title, "link": link,
                               "score": score, "examples": examples or [], "due": _when(due)})


def plural(count: int, one: str, many: str | None = None) -> str:
    """`3 tasks`, `1 task`."""
    return f"{count} {one if count == 1 else (many or one + 's')}"


def _when(due: Any) -> str | None:
    """A due moment as ISO text. The calendar hands its times over already
    serialised, and `iso()` on a string made the whole brief a 500 for anybody
    with an unanswered invitation (audit A)."""
    if not due:
        return None
    return due if isinstance(due, str) else iso(due)
