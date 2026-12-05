"""Whether a feature is on for a caller."""

from __future__ import annotations

import hashlib

from src.core.runtime.features.flag_cache import FlagState


def evaluate(
    *,
    enabled: bool,
    key: str,
    rollout: int,
    user_ids=(),
    roles=(),
    group_ids=(),
    organization_ids=(),
    user_id=None,
    role_code: str | None = None,
    groups=(),
    organization_id=None,
) -> bool:
    """The whole rollout rule, in one place (the flags screen, `/api/me` and
    the gate all call it).

    Read in this order because that is the order that makes a flag usable:
    off means off for everybody; a named person, role, group or organization
    always has it (that is what naming them is for); then the percentage.

    The percentage is a **stable hash of the flag key and the user id**, not a
    random draw. A flag that flickered on and off between requests would be
    worse than no flag: the feature would half-appear, and every bug report
    about it would be unreproducible.
    """
    if not enabled:
        return False
    if user_id is not None and str(user_id) in set(user_ids or ()):
        return True
    if role_code and role_code in set(roles or ()):
        return True
    if groups and set(group_ids or ()) & {str(group) for group in groups}:
        return True
    if organization_id is not None and str(organization_id) in set(organization_ids or ()):
        return True

    percentage = int(rollout or 0)
    if percentage >= 100:
        return True
    if percentage <= 0:
        # Enabled with no rollout and no targets means "on for the people it
        # names", which is nobody — and a flag that claimed to be on for
        # everybody at nought per cent would make the number meaningless.
        return False
    if user_id is None:
        return False
    digest = hashlib.sha256(f"{key}:{user_id}".encode()).hexdigest()
    return int(digest[:8], 16) % 100 < percentage


def state_on(
    state: FlagState | None,
    *,
    user_id=None,
    role_code: str | None = None,
    groups: tuple[str, ...] = (),
    organization_id=None,
) -> bool:
    """The rollout rule for one flag and one reader — see `services.settings.is_on`."""
    if state is None:
        # A key the platform has no row for gates nothing.
        return True
    return evaluate(
        enabled=state.enabled,
        key=state.key,
        rollout=state.rollout_percentage,
        user_ids=state.target_user_ids,
        roles=state.target_roles,
        group_ids=state.target_group_ids,
        organization_ids=state.target_organization_ids,
        user_id=user_id,
        role_code=role_code,
        groups=groups,
        organization_id=organization_id,
    )
