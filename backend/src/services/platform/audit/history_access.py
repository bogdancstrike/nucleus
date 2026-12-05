"""Whose history a reader may see on a record's timeline, without the ledger."""

from __future__ import annotations

from src.core.http.errors import ForbiddenError, NotFoundError, ValidationError
from src.services.platform.audit.ledger import LEDGER_PERMISSION


#: Kinds of record whose history follows from a permission, without the ledger.
_HISTORY_PERMISSIONS = {
    "contract": "records.view",
    "alert_rule": "automations.manage",
    "user": "users.manage",
}


def _may_read_history(session, resource_type: str, resource_id: str, principal) -> bool:
    """Whether this reader may see this record's audit history.

    `records.view` used to be enough for *any* `resource_type`, so a viewer
    could read the role changes of a user, the state of somebody's private
    dashboard, an API client's or a session's history — everything the ledger
    (`audit.view`) exists to keep to auditors. Without the ledger the
    timeline is a record's own history, for records the reader can open.
    """
    if principal.can(LEDGER_PERMISSION):
        return True
    from src.services.records.explorer.registry import resources

    dataset = resources().get(resource_type)
    if dataset is not None:
        return principal.can(dataset.permission)
    if resource_type == "user" and str(resource_id) == str(principal.user_id):
        return True
    needed = _HISTORY_PERMISSIONS.get(resource_type)
    if needed is not None:
        return principal.can(needed)
    reader = _ITEM_READERS.get(resource_type)
    if reader is None:
        return False
    try:
        reader(session, resource_id, principal=principal)
    except (NotFoundError, ForbiddenError, ValidationError):
        return False
    return True


def _kanban_card(session, ident, *, principal):
    from src.services.work.kanban.reading import card

    return card(session, ident, principal=principal)


def _calendar_event(session, ident, *, principal):
    from src.services.work.calendar.events import get

    return get(session, ident, principal=principal)


#: Kinds whose visibility is per item: readable when the item itself is.
_ITEM_READERS = {"kanban_card": _kanban_card, "calendar_event": _calendar_event}
