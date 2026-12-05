"""One record's neighbours, for the graph workbench's *expand*; and the `entity:id` keys both menus send."""

from __future__ import annotations

from typing import Any

from sqlalchemy import func, select

from src.core.http.errors import NotFoundError, ValidationError
from src.core.utils.pagination import parse_uuid
from src.services.records.relationships.linkables import Linkable, _key, _linkables, _may_read
from src.services.records.relationships.network_walk import _edges_within, _node_for

EXPAND_LIMIT = 40
MAX_EXPAND = 200


def _live(model, statement):
    deleted = getattr(model, "deleted_at", None)
    return statement if deleted is None else statement.where(deleted.is_(None))


def resolve(session, raw: Any, principal, linkables: dict[str, Linkable], *, field: str) -> tuple[Any, Linkable]:
    """The row a key names. A record the reader may not see is the same 404 as one that is not there."""
    entity, _, ident = str(raw or "").partition(":")
    by_entity = {linkable.resource_key or linkable.table: linkable for linkable in linkables.values()}
    if not entity or not ident:
        raise ValidationError(f"{field} must be <entity>:<id>.", details={"field": field})
    linkable = by_entity.get(entity)
    if linkable is None:
        raise ValidationError("Unknown entity.", details={"field": field, "entity": entity})
    identifier = parse_uuid(ident, field=field)
    row = session.get(linkable.model, identifier) if _may_read(linkable, principal) else None
    if row is None or getattr(row, "deleted_at", None) is not None:
        raise NotFoundError("That record does not exist.", details={field: str(raw)})
    return row, linkable


def shaped(found: dict[str, tuple[Any, Linkable]], edges: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """`/network`'s node shape, for nodes outside any computed community."""
    degree: dict[str, int] = {}
    for edge in edges:
        edge["bridge"] = False
        for end in (edge["source"], edge["target"]):
            degree[end] = degree.get(end, 0) + 1
    nodes = []
    for key, (row, linkable) in found.items():
        node = _node_for(row, linkable)
        nodes.append({**node, "community": "", "degree": degree.get(key, 0)})
    return nodes


def _inbound(linkables, model, principal):
    """Every readable entity carrying a foreign key into `model`, with that column."""
    for linkable in sorted(linkables.values(), key=lambda item: item.table):
        if not _may_read(linkable, principal):
            continue
        for fk in sorted(linkable.model.__table__.foreign_keys, key=lambda item: item.parent.name):
            if fk.column.table.name == model.__tablename__:
                yield linkable, getattr(linkable.model, fk.parent.name)


def expand(session, key: Any, *, principal, limit: int = EXPAND_LIMIT) -> dict[str, Any]:
    """The record and its one-hop neighbours, both directions, newest first, up to `limit`."""
    principal.require("records.view")
    limit = max(1, min(int(limit or EXPAND_LIMIT), MAX_EXPAND))
    linkables = _linkables()
    row, linkable = resolve(session, key, principal, linkables, field="key")
    found: dict[str, tuple[Any, Linkable]] = {_key(linkable, row.id): (row, linkable)}
    total = 0

    for fk in sorted(linkable.model.__table__.foreign_keys, key=lambda item: item.parent.name):
        target = linkables.get(fk.column.table.name)
        value = getattr(row, fk.parent.name, None)
        if target is None or value is None or not _may_read(target, principal):
            continue
        other = session.get(target.model, value)
        if other is None or getattr(other, "deleted_at", None) is not None:
            continue
        total += 1
        if len(found) <= limit:
            found.setdefault(_key(target, other.id), (other, target))

    for source, column in _inbound(linkables, linkable.model, principal):
        statement = _live(source.model, select(source.model).where(column == row.id))
        count = session.scalar(select(func.count()).select_from(statement.subquery())) or 0
        total += count
        room = limit + 1 - len(found)
        if not count or room <= 0:
            continue
        ordering = getattr(source.model, "updated_at", None) or source.model.id
        for other in session.scalars(statement.order_by(ordering.desc()).limit(room)).unique().all():
            found.setdefault(_key(source, other.id), (other, source))

    edges = _edges_within(found, linkables)
    return {"nodes": shaped(found, edges), "edges": edges, "has_more": total > len(found) - 1, "total": total}
