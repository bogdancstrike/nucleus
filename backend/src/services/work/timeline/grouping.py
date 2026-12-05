"""Timeline bars and the groups they are drawn in: by project, epic or person.

To add a grouping: add its name to `spans.GROUPINGS` and a header function to
`_HEADERS` that returns the group's key and its header for one task.
"""

from __future__ import annotations

from typing import Any

from src.services.work.timeline.paths import _name, _person
from src.services.work.timeline.spans import as_day


def bar(row, span: tuple, *, critical: bool) -> dict[str, Any]:
    """One task as a bar: where it starts and ends, and what it is."""
    first, last, planned = span
    return {
        "id": str(row.id),
        "reference": row.reference,
        "title": row.title,
        "status": row.status,
        "priority": row.priority,
        "kind": row.kind,
        "start": first.isoformat(),
        "end": last.isoformat(),
        "scheduled": planned,
        "progress": int(row.progress or 0),
        "is_milestone": bool(row.is_milestone),
        "story_points": float(row.story_points) if row.story_points is not None else None,
        "project_id": str(row.project_id) if row.project_id else None,
        "epic_id": str(row.epic_id) if row.epic_id else None,
        "assignee": _person(row.assignee),
        "cover_color": row.cover_color,
        "critical": critical,
        "updated_at": row.updated_at.isoformat() if row.updated_at else None,
    }


def _header(key: str, label: str, **rest: Any) -> dict[str, Any]:
    base = {"code": None, "color": None, "start": None, "end": None, "progress": None}
    return {"key": key, "label": label, **base, **rest, "items": []}


def _by_project(row, context) -> tuple[str, dict[str, Any]]:
    project = context["projects"].get(row.project_id)
    if not project:
        return "none", _header("none", "No project")
    key = str(row.project_id)
    return key, _header(
        key, project.name, code=project.code, color=project.color,
        start=as_day(project.start_date).isoformat() if project.start_date else None,
        end=as_day(project.due_date).isoformat() if project.due_date else None,
        progress=int(project.progress or 0),
    )


def _by_epic(row, context) -> tuple[str, dict[str, Any]]:
    epic = row if row.kind == "EPIC" else context["epics"].get(row.epic_id)
    if not epic:
        return "none", _header("none", "No epic")
    key = str(epic.id)
    return key, _header(key, epic.title, code=epic.reference, color=epic.cover_color,
                        progress=int(epic.progress or 0))


def _by_assignee(row, context) -> tuple[str, dict[str, Any]]:
    person = row.assignee
    if not person:
        return "none", _header("none", "Unassigned")
    return str(person.id), _header(str(person.id), _name(person))


_HEADERS = {"project": _by_project, "epic": _by_epic}


def grouped(rows, group: str, *, spans: dict, critical: set, projects: dict, epics: dict) -> list[dict[str, Any]]:
    """The bars in their groups, each group spanning its bars where it has no dates of its own."""
    header_for = _HEADERS.get(group, _by_assignee)
    context = {"projects": projects, "epics": epics}
    buckets: dict[str, dict[str, Any]] = {}
    for row in rows:
        key, header = header_for(row, context)
        buckets.setdefault(key, header)["items"].append(bar(row, spans[row.id], critical=row.id in critical))
    groups = sorted(buckets.values(), key=lambda item: (item["key"] == "none", item["label"].lower()))
    for item in groups:
        item["start"] = item["start"] or min(entry["start"] for entry in item["items"])
        item["end"] = item["end"] or max(entry["end"] for entry in item["items"])
        item["count"] = len(item["items"])
    return groups
