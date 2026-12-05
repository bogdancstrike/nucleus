"""The shortest chain of foreign keys between two records, for the graph workbench's *find path*.

A bidirectional breadth-first search: each side expands a whole level at a
time, one query per table, and the smaller frontier goes next. It stops at
`max_depth` hops or `NODE_BUDGET` records, whichever comes first, and never
walks through an entity the reader may not read or a deleted row.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from src.services.records.relationships.linkables import Linkable, _key, _linkables, _may_read
from src.services.records.relationships.neighbourhood import _inbound, _live, resolve, shaped
from src.services.records.relationships.network_walk import _edges_within

MAX_DEPTH = 6
NODE_BUDGET = 3000

Found = dict[str, tuple[Any, Linkable]]


def _step(session, frontier: Found, linkables, principal, budget: int) -> dict[str, tuple[str, Any, Linkable]]:
    """Everything one hop from the frontier: new key → (the frontier key it was reached from, row, linkable)."""
    reached: dict[str, tuple[str, Any, Linkable]] = {}
    wanted: dict[str, dict[Any, str]] = {}
    by_table: dict[str, dict[Any, str]] = {}
    for key, (row, linkable) in frontier.items():
        by_table.setdefault(linkable.table, {})[row.id] = key
        for fk in linkable.model.__table__.foreign_keys:
            target = linkables.get(fk.column.table.name)
            value = getattr(row, fk.parent.name, None)
            if target is not None and value is not None and _may_read(target, principal):
                wanted.setdefault(target.table, {}).setdefault(value, key)
    for table, parents in sorted(wanted.items()):
        target = linkables[table]
        statement = _live(target.model, select(target.model).where(target.model.id.in_(list(parents))))
        for row in session.scalars(statement.limit(budget)).unique().all():
            reached.setdefault(_key(target, row.id), (parents[row.id], row, target))
    for table, ids in sorted(by_table.items()):
        model = linkables[table].model
        for source, column in _inbound(linkables, model, principal):
            statement = _live(source.model, select(source.model).where(column.in_(list(ids))))
            for row in session.scalars(statement.limit(budget)).unique().all():
                reached.setdefault(_key(source, row.id), (ids[getattr(row, column.key)], row, source))
    return reached


def _chain(meet: str, forward: dict[str, str | None], backward: dict[str, str | None]) -> list[str]:
    path, at = [], meet
    while at is not None:
        path.append(at)
        at = forward[at]
    path.reverse()
    at = backward[meet]
    while at is not None:
        path.append(at)
        at = backward[at]
    return path


def shortest_path(session, start: Any, end: Any, *, principal, max_depth: int = 4) -> dict[str, Any]:
    """`{found, nodes, edges, depth}`, ordered from `start` to `end`."""
    principal.require("records.view")
    max_depth = max(1, min(int(max_depth or 4), MAX_DEPTH))
    linkables = _linkables()
    first, first_linkable = resolve(session, start, principal, linkables, field="from")
    last, last_linkable = resolve(session, end, principal, linkables, field="to")
    rows: Found = {_key(first_linkable, first.id): (first, first_linkable),
                   _key(last_linkable, last.id): (last, last_linkable)}
    origin, target = _key(first_linkable, first.id), _key(last_linkable, last.id)
    sides = [({origin: None}, {origin: rows[origin]}), ({target: None}, {target: rows[target]})]
    meet = origin if origin == target else None
    depth = 0
    while meet is None and depth < max_depth and len(rows) < NODE_BUDGET:
        index = 0 if len(sides[0][1]) <= len(sides[1][1]) else 1
        parents, frontier = sides[index]
        if not frontier:
            break
        reached = _step(session, frontier, linkables, principal, NODE_BUDGET - len(rows))
        nxt: Found = {}
        for key, (parent, row, linkable) in reached.items():
            if key in parents:
                continue
            parents[key] = parent
            rows.setdefault(key, (row, linkable))
            nxt[key] = (row, linkable)
            if meet is None and key in sides[1 - index][0]:
                meet = key
        sides[index] = (parents, nxt)
        depth += 1
    if meet is None:
        return {"found": False, "nodes": [], "edges": [], "depth": 0}
    keys = _chain(meet, sides[0][0], sides[1][0])
    found = {key: rows[key] for key in keys}
    edges = [next(e for e in _edges_within({a: rows[a], b: rows[b]}, linkables)) for a, b in zip(keys, keys[1:])]
    return {"found": True, "nodes": shaped(found, edges), "edges": edges, "depth": len(keys) - 1}
