"""Citations in an answer: [n] markers mapped to passages, and the extractive fallback."""

from __future__ import annotations

import re
from typing import Any


_MARKER = re.compile(r"\[(\d{1,2})\]")


def cite(text: str, sources: list[dict[str, Any]]) -> tuple[str, list[dict[str, Any]]]:
    """Keep the markers that name a real source, renumbered by first appearance."""
    by_n = {source["n"]: source for source in sources}
    order: dict[int, int] = {}
    for match in _MARKER.finditer(text or ""):
        n = int(match.group(1))
        if n in by_n and n not in order:
            order[n] = len(order) + 1

    def renumber(match: re.Match) -> str:
        n = int(match.group(1))
        return f"[{order[n]}]" if n in order else ""

    answer = _MARKER.sub(renumber, text or "").strip()
    citations = []
    for original, new in order.items():
        source = by_n[original]
        citations.append({**_citation(source), "n": new})
    return answer, citations


def _citation(source: dict[str, Any]) -> dict[str, Any]:
    return {
        "n": source["n"],
        "chunk_id": source["chunk_id"],
        "document_id": source["document_id"],
        "collection_id": source.get("collection_id"),
        "file_id": source["file_id"],
        "file_name": source["file_name"],
        "extension": source["extension"],
        "page": source["page"],
        "heading": source["heading"],
        "quote": source["text"][:600],
        "boxes": source["boxes"],
        "score": source["score"],
    }


def _strip_markers(text: str) -> str:
    return _MARKER.sub("", text)


def _extractive(sources: list[dict[str, Any]]) -> tuple[str, list[dict[str, Any]]]:
    """The no-model answer: the best passages' opening sentences, cited.

    What a key-less installation (and the test suite) answers with — honest
    about being extractive, and still exercising citations end to end.
    """
    lines = []
    for source in sources[:2]:
        first = re.split(r"(?<=[.!?])\s+", source["text"].strip())[0][:280]
        lines.append(f"- {first} [{source['n']}]")
    text = "From the documents (extractive answer, no AI model configured):\n\n" + "\n".join(lines)
    return cite(text, sources)
