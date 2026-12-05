"""The developer portal (§31): the API reference, captured examples, usage per client."""

from __future__ import annotations

from typing import Any

from src.api.handler import Call, endpoint
from src.core.auth import authenticated, me, optional_json_object, requires
from src.core.data.db import session_scope
from src.services.platform import developer_portal as service


@authenticated
@endpoint
def reference(call: Call):
    """Every endpoint, grouped, with who may call it and a real example where one is captured."""
    with session_scope() as session:
        return service.reference(session, principal=me()), 200


@requires("api.manage")
def examples(app=None, operation: str = "", request=None, **_: Any):
    """Keep a successful try-it call as that route's example."""
    with session_scope() as session:
        return service.capture(session, optional_json_object(), principal=me()), 201


@requires("api.manage")
@endpoint
def usage(call: Call):
    """Requests, errors, latency and busiest routes over a window — overall or per API client."""
    args = call.args
    with session_scope() as session:
        return service.usage(session, args, principal=me()), 200
