"""The action registry (strategy table) and what the editor is told about it."""

from __future__ import annotations


from src.services.automation.workflows.actions import Action
from src.services.automation.workflows.messages import _email, _notify
from src.services.automation.workflows.record_actions import (
    _assign,
    _create_record,
    _task,
    _update_field,
)
from src.services.automation.workflows.webhook import _webhook

#: The catalogue. Declared here, published by the API, rendered by the editor.
ACTIONS: dict[str, Action] = {
    action.kind: action
    for action in (
        Action(
            kind="NOTIFY",
            label="Notify people",
            description="An in-app notification, delivered live if they are looking.",
            needs=("recipients",),
            run=_notify,
        ),
        Action(
            kind="EMAIL",
            label="Send an email",
            description="Queued into the mailbox; an email template supplies the wording.",
            needs=("recipients",),
            run=_email,
        ),
        Action(
            kind="TASK",
            label="Raise a task",
            description="A task in the normal queue, so the follow-up is visible work.",
            needs=(),
            run=_task,
        ),
        Action(
            kind="WEBHOOK",
            label="Call a webhook",
            description="One POST to an address you configure, with the match in the body.",
            needs=("url",),
            run=_webhook,
        ),
        Action(
            kind="UPDATE_FIELD",
            label="Update a field",
            description="Set one field on the record, validated like a form edit.",
            needs=("field",),
            run=_update_field,
        ),
        Action(
            kind="ASSIGN",
            label="Assign",
            description="Give the record to a person, or to the workflow's owner.",
            needs=("assignee",),
            run=_assign,
        ),
        Action(
            kind="CREATE_RECORD",
            label="Create a record",
            description="A new record in any dataset, filled in from this one.",
            needs=("resource_type",),
            run=_create_record,
        ),
    )
}


#: What the step-by-step form editor can configure. The rest are canvas-only.
FORM_ACTIONS = ("NOTIFY", "EMAIL", "TASK", "WEBHOOK")
