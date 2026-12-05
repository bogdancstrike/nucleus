"""The seed, checked without a database: seed determinism announcement."""

from __future__ import annotations

from tests.seed_support import world  # noqa: F401


def test_announcement_receipts_belong_to_people_it_was_addressed_to(world):
    """A receipt from somebody outside the audience is a row that says a notice
    reached a reader it was never shown to."""
    by_id = {item.id: item for item in world.announcements}
    roles = {user.id: user.role_id for user in world.users}
    role_codes = {role.id: role.code for role in world.roles}

    assert world.announcement_receipts, "nobody has read anything"
    for receipt in world.announcement_receipts:
        notice = by_id[receipt.announcement_id]
        assert notice.status == "PUBLISHED", "a receipt against an unpublished notice"
        audience = list(notice.audience_roles or [])
        if audience:
            assert role_codes.get(roles.get(receipt.user_id)) in audience
        # Read before acknowledged, always: agreeing to something unread is
        # not a state the product can produce.
        assert receipt.read_at is not None
        if receipt.acknowledged_at is not None:
            assert notice.requires_acknowledgement
            assert receipt.acknowledged_at >= receipt.read_at


def test_announcement_receipts_are_unique_per_reader(world):
    keys = [(r.announcement_id, r.user_id) for r in world.announcement_receipts]
    assert len(keys) == len(set(keys))
