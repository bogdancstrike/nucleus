"""Whether a flag is on for a caller."""

from __future__ import annotations

from uuid import UUID

from src.core.runtime.features import evaluate
from src.models.platform import FeatureFlag


def enabled_for(session, principal) -> dict[str, bool]:
    """Every flag the platform *has*, and whether it is on for this reader.

    Published with the profile, beside the permission list, because the two
    answer the same shape of question — *what may this person see* — and a
    client that had to ask a second endpoint would render the page once
    without the answer and again with it.

    **A map rather than a list of the enabled ones, and the difference is a
    bug this had.** A client holding only "what is on" cannot tell a flag that
    is off from one that does not exist, so an unknown key reads as off — and a
    page gated on a flag nobody has created yet disappears. A feature that has
    no flag is not a feature somebody switched off; it is one nothing is gating.
    The client can only draw that distinction if it is told both.

    Computed with `is_on`, the same function the flags screen reports
    `on_for_me` with. A flag is a rollout rule, and a second implementation of
    it in the browser is how "it says it is on and I do not have it" becomes
    unanswerable.
    """
    from src.core.runtime import features

    del session  # read through the shared, cached snapshot instead
    return features.enabled_map(principal)


def is_on(
    row: FeatureFlag,
    *,
    user_id: UUID | None,
    role_code: str | None,
    groups: tuple[str, ...] | list[str] = (),
    organization_id: UUID | str | None = None,
) -> bool:
    """Whether one flag *row* is on for one person — see `evaluate`."""
    return evaluate(
        enabled=bool(row.enabled),
        key=row.key,
        rollout=int(row.rollout_percentage or 0),
        user_ids=row.target_user_ids or (),
        roles=row.target_roles or (),
        group_ids=getattr(row, "target_group_ids", None) or (),
        organization_ids=getattr(row, "target_organization_ids", None) or (),
        user_id=user_id,
        role_code=role_code,
        groups=groups,
        organization_id=organization_id,
    )
