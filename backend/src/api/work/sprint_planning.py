"""Backlog and sprint endpoints: placing work, sprint lifecycle, velocity and epics (§64)."""

from __future__ import annotations

from typing import Any

from src.core.auth import me, requires
from src.core.data.db import session_scope
from src.services.work import sprints, task_planning
from src.api.work.planning import _args, _catch_up, _json, _method


@requires("tasks.view")
def backlog(app=None, operation: str = "", request=None, **_: Any):
    _catch_up()
    with session_scope() as session:
        return sprints.backlog(session, _args(request), principal=me()), 200


@requires("tasks.view")
def backlog_place(app=None, operation: str = "", request=None, **_: Any):
    with session_scope() as session:
        return sprints.place(session, _json(request), principal=me()), 200


@requires("tasks.view")
def sprint_collection(app=None, operation: str = "", request=None, **_: Any):
    principal = me()
    if _method(request) == "POST":
        with session_scope() as session:
            return sprints.create(session, _json(request), principal=principal), 201
    _catch_up()
    with session_scope() as session:
        return sprints.listing(session, _args(request), principal=principal), 200


@requires("tasks.view")
def sprint_item(app=None, operation: str = "", request=None, sprint_id=None, **_: Any):
    principal = me()
    with session_scope() as session:
        if _method(request) == "PUT":
            return sprints.update(session, sprint_id, _json(request), principal=principal), 200
        if _method(request) == "DELETE":
            return sprints.remove(session, sprint_id, principal=principal), 200
        return sprints.detail(session, sprint_id, principal=principal), 200


@requires("tasks.view")
def sprint_start(app=None, operation: str = "", request=None, sprint_id=None, **_: Any):
    with session_scope() as session:
        return sprints.start(session, sprint_id, _json(request), principal=me()), 200


@requires("tasks.view")
def sprint_complete(app=None, operation: str = "", request=None, sprint_id=None, **_: Any):
    with session_scope() as session:
        return sprints.complete(session, sprint_id, _json(request), principal=me()), 200


@requires("tasks.view")
def velocity(app=None, operation: str = "", request=None, **_: Any):
    with session_scope() as session:
        return sprints.velocity(session, _args(request), principal=me()), 200


@requires("tasks.view")
def epics(app=None, operation: str = "", request=None, **_: Any):
    with session_scope() as session:
        return task_planning.epics(session, _args(request), principal=me()), 200
