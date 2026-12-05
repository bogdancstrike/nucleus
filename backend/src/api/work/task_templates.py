"""Task templates and lane limits: the reusable shapes of work (§65)."""

from __future__ import annotations

from typing import Any

from src.core.auth import me, requires
from src.core.data.db import session_scope
from src.services.work import task_planning, task_templates
from src.api.work.planning import _args, _json, _method


@requires("tasks.view")
def lanes(app=None, operation: str = "", request=None, **_: Any):
    principal = me()
    with session_scope() as session:
        if _method(request) == "PUT":
            return task_planning.set_lanes(session, _json(request), principal=principal), 200
        return task_planning.lanes(session, principal=principal), 200


@requires("tasks.view")
def template_collection(app=None, operation: str = "", request=None, **_: Any):
    principal = me()
    with session_scope() as session:
        if _method(request) == "POST":
            return task_templates.create_template(session, _json(request), principal=principal), 201
        return task_templates.templates(session, _args(request), principal=principal), 200


@requires("tasks.view")
def template_item(app=None, operation: str = "", request=None, template_id=None, **_: Any):
    principal = me()
    with session_scope() as session:
        if _method(request) == "PUT":
            return task_templates.update_template(session, template_id, _json(request), principal=principal), 200
        if _method(request) == "DELETE":
            return task_templates.remove_template(session, template_id, principal=principal), 200
        return task_templates.template(session, template_id, principal=principal), 200


@requires("tasks.view")
def template_use(app=None, operation: str = "", request=None, template_id=None, **_: Any):
    with session_scope() as session:
        return task_templates.use_template(session, template_id, _json(request), principal=me()), 201
