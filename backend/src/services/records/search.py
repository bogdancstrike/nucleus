"""One question asked of every dataset at once (§32).

Data Explorer answers "which tasks match this?"; global search answers "where
does this appear at all?" — the question somebody has when they know a
reference number and not which screen it belongs to.

Two decisions shape the implementation.

**It reuses the explorer's resource declarations.** The datasets, their
searchable fields and the permission each needs are declared once in
`services/explorer.py`; global search adds no second list to keep in step, and
a resource the caller may not read is not searched rather than searched and
filtered afterwards.

**Ranking happens in SQL, and is explainable.** Results from six tables have to
be ordered against each other, so each row is scored by *how* it matched — an
exact value beats a prefix, which beats an occurrence in the middle of a
sentence — and by which field matched, since a reference is a stronger signal
than a description. The score is returned with each hit so the interface can
say why something is at the top, and a test can assert the order rather than
observe it.
"""

from __future__ import annotations

from typing import Any


from src.core.http.errors import ValidationError
from src.core.data.query import MAX_FILTER_CHARS
from src.services.records.explorer import resources
from src.services.records.search_ranking import _statement
from src.services.records.search_results import _field_label, _per_resource, _snippet

#: Below this, a term matches so much that the ranking is noise.
MIN_TERM = 2


def search(session, args, *, principal) -> dict[str, Any]:
    """Search every dataset the caller may read, grouped and ranked."""
    term = str(args.get("q") or "").strip()
    if len(term) > MAX_FILTER_CHARS:
        raise ValidationError(f"q must be at most {MAX_FILTER_CHARS} characters")

    per_resource = _per_resource(args)
    if len(term) < MIN_TERM:
        # Not an error: an empty box is the normal state of a search page, and
        # "type at least two characters" is guidance, not a failure.
        return {"query": term, "total": 0, "groups": [], "truncated": False}

    groups: list[dict[str, Any]] = []
    total = 0
    truncated = False

    for resource in resources().values():
        if not principal.can(resource.permission) or not resource.fields.searchable:
            continue
        statement = _statement(resource, term)
        rows = session.execute(statement.limit(per_resource + 1)).all()
        if not rows:
            continue
        more = len(rows) > per_resource
        truncated = truncated or more
        hits = rows[:per_resource]
        total += len(hits)
        groups.append({
            "resource_type": resource.key,
            "label": resource.label,
            "description": resource.description,
            # Where this dataset lives, so a caller can offer the record's own
            # page rather than a query string that happens to select it. The
            # declaration already carries it (`Resource.path`) and the
            # catalogue publishes it; a search hit that did not was the one
            # place a caller had to guess (§31, §32).
            "path": resource.path,
            "has_more": more,
            "items": [
                {
                    "id": str(row.id),
                    "label": str(row.label),
                    "summary": str(row.summary),
                    "score": int(row.score or 0),
                    "matched_field": row.matched_field or "",
                    "matched_label": _field_label(resource, row.matched_field),
                    "snippet": _snippet(str(row.matched_value or ""), term),
                    "resource_type": resource.key,
                }
                for row in hits
            ],
        })

    # Strongest group first: the reader's answer is usually in one dataset, and
    # scanning six headings to find it defeats the point of ranking at all.
    groups.sort(key=lambda group: group["items"][0]["score"], reverse=True)
    return {"query": term, "total": total, "groups": groups, "truncated": truncated}
