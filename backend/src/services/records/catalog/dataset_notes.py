"""Profiling a dataset: field entries, operators and the notes a reader should see."""

from __future__ import annotations

from typing import Any

from src.services.records.explorer import Resource


#: Below this share of rows carrying a value, a field is worth remarking on.
SPARSE_BELOW = 0.5


#: A dataset nothing has touched in this long is worth remarking on too.
STALE_AFTER_DAYS = 90


def _field_entry(spec, present: Any, total: int) -> dict[str, Any]:
    filled = int(present or 0)
    return {
        "name": spec.name,
        "label": spec.title,
        "kind": spec.kind,
        "filterable": spec.filterable,
        "sortable": spec.sortable,
        "searchable": spec.searchable,
        "facet": spec.facet,
        "choices": list(spec.choices),
        "operators": sorted(_operators(spec)),
        "filled": filled,
        # Rounded to a tenth: "97.3% complete" is actionable, "97.2841%" is noise.
        "completeness": round(filled / total * 100, 1) if total else 0.0,
    }


def _operators(spec) -> frozenset[str]:
    from src.core.data.query import OPERATORS, OPERATORS_BY_KIND

    return OPERATORS_BY_KIND.get(spec.kind, OPERATORS) if spec.filterable else frozenset()


def _notes(resource: Resource, fields: list[dict[str, Any]], total: int, newest) -> list[dict[str, str]]:
    """What a reader should know before trusting this dataset.

    Observations, not judgements: a mostly-empty optional field is normal, and
    saying so beside the number is what stops somebody reading 12% as a defect.
    """
    notes: list[dict[str, str]] = []
    if total == 0:
        notes.append({
            "level": "warning",
            "message": "This dataset is empty, so filters on it return nothing.",
        })
        return notes

    sparse = [field for field in fields if field["completeness"] < SPARSE_BELOW * 100]
    if sparse:
        names = ", ".join(field["label"] for field in sparse[:5])
        notes.append({
            "level": "info",
            "message": (
                f"Fewer than half the records carry a value for {names}"
                f"{' and others' if len(sparse) > 5 else ''}. "
                "Filtering on one of those narrows the results twice: by the "
                "condition, and by which records were filled in at all."
            ),
        })

    if newest is not None:
        from src.core.utils.clock import now

        age = (now() - newest).days
        if age > STALE_AFTER_DAYS:
            notes.append({
                "level": "warning",
                "message": f"Nothing in this dataset has changed for {age} days.",
            })

    if not resource.fields.searchable:
        notes.append({
            "level": "info",
            "message": "No field here is free-text searchable, so a plain term will not match it.",
        })
    return notes
