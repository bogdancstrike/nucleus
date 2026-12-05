"""The record network around a set of anchors."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import ValidationError
from src.services.records.explorer import resources
from src.services.records.relationships.anchors import _anchor_records, _rows_per_anchor
from src.services.records.relationships.communities import _cluster
from src.services.records.relationships.linkables import (
    NETWORK_ANCHORS,
    NETWORK_LIMIT,
    Linkable,
    _inbound_relations,
    _key,
    _linkables,
)
from src.services.records.relationships.network_walk import _edges_within, _hop_out, _node_for


def network(
    session,
    *,
    principal,
    focus: Any = None,
    limit: int = NETWORK_LIMIT,
    anchors: int = NETWORK_ANCHORS,
) -> dict[str, Any]:
    """A real slice of the record graph, clustered into communities (§50).

    The connection map above answers *how do the entity types connect?* This
    answers the question after it — *how do the actual records cluster?* — and
    that is a question about structure, not about any one row: a customer, the
    orders and tickets that name them, the project those tickets are against
    and the people who work them form a community that no single record's page
    can show.

    Built in three steps, each bounded:

    1. **Anchors** — the focus records the most rows point at.
    2. **One hop in** — the newest rows pointing at each anchor, capped *per
       anchor* so one enormous customer cannot spend the whole budget.
    3. **One hop out** — what those rows themselves point at: the project a
       ticket is against, the person who owns an order. This step is what
       produces *bridges*; without it every cluster is an island, and a
       clustering of islands is arithmetic rather than a finding.

    Edges are then derived from the final node set rather than accumulated on
    the way in, so an edge exists exactly when both of its ends are on screen.

    The clustering is :mod:`src.core.data.graph`'s Louvain, computed here so every
    viewer sees the same partition and the browser only has to draw it.
    """
    linkables = _linkables()
    focus_key = str(focus or "customer")
    resource = resources().get(focus_key)
    if resource is None:
        raise ValidationError(
            "Unknown dataset.",
            details={"focus": focus_key, "available": sorted(resources())},
        )
    principal.require(resource.permission)

    anchors = max(2, min(int(anchors or NETWORK_ANCHORS), 40))
    limit = max(20, min(int(limit or NETWORK_LIMIT), 600))

    focus_linkable = linkables[resource.model.__tablename__]
    inbound = _inbound_relations(resource.model, linkables, principal)

    #: key → (row, linkable). One place, so edges can be derived from it.
    found: dict[str, tuple[Any, Linkable]] = {}

    anchor_rows = _anchor_records(session, resource, inbound, anchors)
    for row in anchor_rows:
        found[_key(focus_linkable, row.id)] = (row, focus_linkable)
    anchor_ids = [row.id for row in anchor_rows]

    hop_one: list[tuple[Any, Linkable]] = []
    for linkable, _column_name, column in inbound:
        for row in _rows_per_anchor(session, linkable, column, anchor_ids):
            key = _key(linkable, row.id)
            if key in found or len(found) >= limit:
                continue
            found[key] = (row, linkable)
            hop_one.append((row, linkable))

    for key, (row, linkable) in _hop_out(
        session, [*hop_one, *((row, focus_linkable) for row in anchor_rows)],
        linkables, principal, limit - len(found),
    ).items():
        found.setdefault(key, (row, linkable))

    nodes = {
        key: _node_for(row, linkable, anchor=linkable is focus_linkable)
        for key, (row, linkable) in found.items()
    }
    return _cluster(nodes, _edges_within(found, linkables), resource, focus_key, principal)
