"""Which flags are on for one person: their groups, context and the map the client receives."""

from __future__ import annotations

from typing import Any

from src.core.runtime.feature_catalogue import FEATURES_BY_KEY
from src.core.runtime.features.flag_cache import FlagState, snapshot
from src.core.runtime.features.evaluation import state_on


def _group_ids(user_id) -> tuple[str, ...]:
    """The ids *and* names of a person's groups, for group targeting."""
    from sqlalchemy import text

    from src.core.data.db import session_scope

    try:
        with session_scope() as session:
            rows = session.execute(
                text(
                    "SELECT g.id::text, g.name FROM groups g JOIN user_groups ug ON ug.group_id = g.id "
                    "WHERE ug.user_id = :uid"
                ),
                {"uid": str(user_id)},
            ).all()
    except Exception:  # pragma: no cover - a missing table must not break evaluation
        return ()
    return tuple(value for row in rows for value in row)


def _principal_context(principal) -> dict[str, Any]:
    if principal is None:
        return {}
    groups = tuple(getattr(principal, "groups", ()) or ())
    return {
        "user_id": principal.user_id,
        "role_code": principal.role_code,
        "groups": groups,
        "organization_id": principal.organization_id,
    }


def enabled_map(principal, states: dict[str, FlagState] | None = None) -> dict[str, bool]:
    """Every flag the platform has, and whether it is on for `principal`.

    Parents count: a child whose parent is off is off. Group targets are only
    looked up when some flag targets a group, which is rare.
    """
    states = snapshot() if states is None else states
    context = _principal_context(principal)
    if principal is not None and any(state.target_group_ids for state in states.values()):
        context["groups"] = tuple(context.get("groups", ())) + _group_ids(principal.user_id)
    own = {
        key: (state.enabled if principal is None else state_on(state, **context))
        for key, state in states.items()
    }

    def resolved(key: str, seen: frozenset[str] = frozenset()) -> bool:
        if not own.get(key, True):
            return False
        feature = FEATURES_BY_KEY.get(key)
        if feature is None:
            return own.get(key, True)
        return all(resolved(parent, seen | {key}) for parent in feature.requires if parent not in seen)

    return {key: resolved(key) for key in sorted(own)}


def is_enabled(key: str, principal=None) -> bool:
    """Whether one feature is on for `principal` (or globally, with None)."""
    states = snapshot()
    if key not in states and key not in FEATURES_BY_KEY:
        return True
    return enabled_map(principal, states).get(key, True)


def globally_enabled(key: str) -> bool:
    """For background work and anonymous callers: is the switch on at all?"""
    return is_enabled(key, None)
