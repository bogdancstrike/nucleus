"""Walking outward from one record: hops, the edges among the nodes found, node labels."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.services.records.relationships.linkables import (
    NETWORK_PEOPLE,
    Linkable,
    _key,
    _label_for,
    _may_read,
    _node,
    _plural,
)


def _hop_out(
    session,
    rows: list[tuple[Any, Linkable]],
    linkables: dict[str, Linkable],
    principal,
    budget: int,
) -> dict[str, tuple[Any, Linkable]]:
    """What the pulled rows themselves point at, fetched one query per table.

    Deliberately includes people. A shared account manager is often the only
    honest reason two customers belong in one cluster, and a graph of records
    without the people on them draws colleagues as strangers.
    """
    wanted: dict[str, set[Any]] = {}
    for row, linkable in rows:
        for fk in linkable.model.__table__.foreign_keys:
            target = linkables.get(fk.column.table.name)
            if target is None or not _may_read(target, principal):
                continue
            value = getattr(row, fk.parent.name, None)
            if value is not None:
                wanted.setdefault(target.table, set()).add(value)

    reached: dict[str, tuple[Any, Linkable]] = {}
    for table, identifiers in sorted(wanted.items()):
        if budget <= 0:
            break
        target = linkables[table]
        cap = NETWORK_PEOPLE if table == "users" else budget
        found = session.scalars(
            select(target.model).where(target.model.id.in_(sorted(identifiers)[:cap]))
        ).unique().all()
        for row in found[:budget]:
            reached[_key(target, row.id)] = (row, target)
            budget -= 1
    return reached


def _edges_within(
    found: dict[str, tuple[Any, Linkable]], linkables: dict[str, Linkable]
) -> list[dict[str, Any]]:
    """Every foreign key whose *both* ends are on screen.

    Derived rather than accumulated, so the picture cannot contain a line to
    something that was cut for the node budget.
    """
    edges: list[dict[str, Any]] = []
    seen: set[tuple[str, str, str]] = set()
    for key, (row, linkable) in found.items():
        for fk in sorted(linkable.model.__table__.foreign_keys, key=lambda item: item.parent.name):
            target = linkables.get(fk.column.table.name)
            if target is None:
                continue
            value = getattr(row, fk.parent.name, None)
            if value is None:
                continue
            other = _key(target, value)
            if other == key or other not in found:
                continue
            signature = (key, other, fk.parent.name)
            if signature in seen:
                continue
            seen.add(signature)
            edges.append({
                "source": key,
                "target": other,
                "relation": fk.parent.name,
                "label": _label_for(fk.parent.name),
            })
    return edges


def _node_for(row, linkable: Linkable, *, anchor: bool = False) -> dict[str, Any]:
    node = _node(row, linkable)
    node["key"] = _key(linkable, row.id)
    node["entity_label"] = _plural(linkable)
    node["anchor"] = anchor
    node["status"] = str(getattr(row, "status", "") or "")
    return node
