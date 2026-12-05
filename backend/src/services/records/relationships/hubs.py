"""The most-connected records along each kind of relationship."""

from __future__ import annotations

from typing import Any

from sqlalchemy import func, select

from src.services.records.relationships.linkables import Linkable, _node


#: How many of the strongest relations to profile for hub records. Each costs
#: one GROUP BY, so this is a budget rather than a preference.
PROFILED_EDGES = 6


#: Hub records per profiled relation.
HUBS_PER_EDGE = 4


def _hubs(session, edges: list[dict[str, Any]], readable: dict[str, Linkable]) -> list[dict[str, Any]]:
    """The records the most rows point at, along the strongest relations.

    One GROUP BY per profiled relation rather than a count per record: asking
    "how connected is this customer?" of three hundred customers one at a time
    is three hundred round trips for a panel nobody would wait for.
    """
    by_table = {linkable.resource_key or table: linkable for table, linkable in readable.items()}
    hubs: list[dict[str, Any]] = []

    for edge in edges[:PROFILED_EDGES]:
        source = by_table.get(edge["source"])
        target = by_table.get(edge["target"])
        if source is None or target is None:
            continue
        column = getattr(source.model, edge["relation"], None)
        if column is None:
            continue

        counted = (
            select(column.label("target_id"), func.count().label("total"))
            .select_from(source.model)
            .where(column.isnot(None))
            .group_by(column)
            .order_by(func.count().desc())
            .limit(HUBS_PER_EDGE)
        )
        deleted = getattr(source.model, "deleted_at", None)
        if deleted is not None:
            counted = counted.where(deleted.is_(None))

        rows = session.execute(counted).all()
        if not rows:
            continue

        found = {
            row.id: row
            for row in session.scalars(
                select(target.model).where(target.model.id.in_([r.target_id for r in rows]))
            ).unique().all()
        }
        for target_id, total in rows:
            record = found.get(target_id)
            if record is None:
                continue
            node = _node(record, target)
            hubs.append({
                **node,
                "resource_type": target.resource_key or target.table,
                "connections": int(total),
                "via": edge["label"],
                "via_label": f"{edge['source_label']} · as {edge['label'].lower()}",
            })

    hubs.sort(key=lambda hub: hub["connections"], reverse=True)
    return hubs
