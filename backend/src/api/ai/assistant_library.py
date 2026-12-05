"""The assistant's library endpoints: projects, saved prompts, tool switches and the context meter.

Every one needs `ai.use`, and every row is private to its owner.
"""

from __future__ import annotations

from src.api.handler import Call, endpoint
from src.core.auth import me, requires
from src.core.data.db import session_scope
from src.services.ai import assistant as service
from src.services.ai import usage as ai

AI = ai.AI_PERMISSION


@requires(AI)
@endpoint
def projects(call: Call):
    """The caller's projects, or a new one."""
    with session_scope() as session:
        if call.method == "POST":
            return service.create_project(session, call.body, principal=me()), 201
        return service.list_projects(session, principal=me()), 200


@requires(AI)
@endpoint
def project(call: Call, project_id=None):
    """One project; rename it or change its instructions; delete it (its conversations stay, unfiled)."""
    with session_scope() as session:
        if call.method == "PATCH":
            return service.update_project(session, project_id, call.body, principal=me()), 200
        if call.method == "DELETE":
            return service.delete_project(session, project_id, principal=me()), 200
        return service.get_project(session, project_id, principal=me()), 200


@requires(AI)
@endpoint
def prompts(call: Call):
    """The caller's saved prompts (most recently used first), or a new one."""
    with session_scope() as session:
        if call.method == "POST":
            return service.create_prompt(session, call.body, principal=me()), 201
        return service.list_prompts(session, principal=me()), 200


@requires(AI)
@endpoint
def prompt(call: Call, prompt_id=None):
    """Change a saved prompt, or delete it."""
    with session_scope() as session:
        if call.method == "DELETE":
            return service.delete_prompt(session, prompt_id, principal=me()), 200
        return service.update_prompt(session, prompt_id, call.body, principal=me()), 200


@requires(AI)
@endpoint
def prompt_use(call: Call, prompt_id=None):
    """Stamp a saved prompt as used now."""
    with session_scope() as session:
        return service.use_prompt(session, prompt_id, principal=me()), 200


@requires(AI)
@endpoint
def tools(call: Call):
    """The Data-mode tools, and which this reader has switched on."""
    with session_scope() as session:
        return service.tools(session, principal=me()), 200


@requires(AI)
@endpoint
def context(call: Call, conversation_id=None):
    """How full a conversation's context is: system prompt and history, against the budget."""
    with session_scope() as session:
        return service.conversation_context(session, conversation_id, principal=me()), 200
