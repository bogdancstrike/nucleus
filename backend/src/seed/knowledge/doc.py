"""A seeded knowledge document's shape (`Doc`) and the page geometry it is rendered on."""

from __future__ import annotations

from dataclasses import dataclass

PAGE_W, PAGE_H = 595.0, 842.0


MARGIN = 64.0


BODY_W = PAGE_W - 2 * MARGIN


@dataclass(frozen=True)
class Doc:
    name: str
    title: str
    #: (heading, [paragraphs]) in reading order.
    sections: tuple[tuple[str, tuple[str, ...]], ...]
