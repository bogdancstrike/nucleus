"""Which activity a reader may see."""

from __future__ import annotations


#: The ledger permission: whoever holds it reads every kind of entry.
AUDIT_PERMISSION = "audit.view"


def readable_types(principal) -> set[str] | None:
    """The resource types whose entries this reader may see; None for all.

    The feed is written by `core/audit` for *every* audited change — feature
    flags, API clients, groups, sessions, security events, private boards and
    dashboards — and it used to be shown whole to anyone with `records.view`.
    Without the ledger, the feed is the business records the reader can open.
    """
    if principal is None or principal.can(AUDIT_PERMISSION):
        return None
    from src.services.records.explorer import resources

    allowed = {key for key, resource in resources().items() if principal.can(resource.permission)}
    if principal.can("records.view"):
        allowed.add("contract")
    return allowed
