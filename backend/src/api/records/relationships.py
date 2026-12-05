"""How one record connects to the rest (§44, §50)."""

from __future__ import annotations

from typing import Any

from src.api.handler import Call, endpoint
from src.core.auth import me, requires
from src.core.data.db import session_scope
from src.services.records import relationships as service


@requires("records.view")
@endpoint
def overview(call: Call):
    """The connection map itself, before any record has been chosen.

    An explorer that opens on an empty search box asks the reader to already
    know what they are looking for; this answers the question they arrive with.
    """
    with session_scope() as session:
        return service.overview(session, principal=me()), 200


@requires("records.view")
def item(app=None, operation: str = "", request=None, resource_type=None, record_id=None, **_: Any):
    """Everything this record points at, and everything pointing at it."""
    args = request.args if request is not None else {}
    with session_scope() as session:
        sample = args.get("sample")
        return service.graph(
            session, resource_type, record_id, principal=me(),
            **({"sample": int(sample)} if str(sample or "").isdigit() else {}),
        ), 200


@requires("records.view")
def network(app=None, operation: str = "", request=None, **_: Any):
    """A slice of the record graph, clustered into communities.

    The clustering is computed here rather than in the browser so that every
    viewer sees the same partition — a force simulation seeded by the client
    would draw a different answer on every reload.
    """
    args = request.args if request is not None else {}
    with session_scope() as session:
        return service.network(
            session,
            principal=me(),
            focus=args.get("focus"),
            **{
                key: int(args[key])
                for key in ("limit", "anchors")
                if str(args.get(key) or "").isdigit()
            },
        ), 200


def _whole(args, name: str) -> dict[str, int]:
    """`?limit=40` as an int when sent; anything but digits is a 400 naming it."""
    from src.core.http.errors import ValidationError

    raw = str(args.get(name) or "").strip()
    if not raw:
        return {}
    if not raw.isdigit():
        raise ValidationError(f"{name} must be a whole number.", details={"field": name})
    return {name: int(raw)}


@requires("records.view")
@endpoint
def expand(call: Call):
    """A record's one-hop neighbours, in `/network`'s node and edge shapes."""
    with session_scope() as session:
        return service.expand(session, call.args.get("key"), principal=me(), **_whole(call.args, "limit")), 200


@requires("records.view")
@endpoint
def path(call: Call):
    """The shortest chain of links between two records, from → to."""
    args = call.args
    with session_scope() as session:
        return service.shortest_path(session, args.get("from"), args.get("to"), principal=me(),
                                     **_whole(args, "max_depth")), 200
