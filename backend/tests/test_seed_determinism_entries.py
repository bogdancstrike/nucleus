"""The seed, checked without a database: seed determinism entries."""

from __future__ import annotations

from tests.seed_support import world  # noqa: F401


def test_unique_constraints_are_respected(world):
    for collection, key in (
        (world.users, "email"),
        (world.users, "username"),
        (world.projects, "code"),
        (world.tasks, "reference"),
        (world.customers, "code"),
        (world.orders, "reference"),
        (world.organizations, "slug"),
        (world.email_messages, "message_ref"),
    ):
        values = [getattr(row, key) for row in collection]
        assert len(values) == len(set(values)), f"duplicate {key}"

    composite = [(f.user_id, f.resource_type, f.resource_id) for f in world.favorites]
    assert len(composite) == len(set(composite))
    links = [(t.tag_id, t.resource_type, t.resource_id) for t in world.tag_links]
    assert len(links) == len(set(links))


def test_statuses_are_spread_not_uniform(world):
    """Weighted draws are what make a board look like a real backlog rather
    than a bar chart of equal columns."""
    counts: dict = {}
    for task in world.tasks:
        counts[task.status] = counts.get(task.status, 0) + 1
    assert len(counts) >= 5
    assert max(counts.values()) > min(counts.values()) * 1.5


def test_some_values_are_deliberately_missing(world):
    """Empty states, "—" placeholders and the `is empty` filter need something
    genuinely absent to act on."""
    assert any(c.satisfaction is None for c in world.customers)
    assert any(c.satisfaction is not None for c in world.customers)
    assert any(t.assignee_id is None for t in world.tasks)


def test_audit_entries_carry_a_readable_diff(world):
    """§21 is only useful if the drawer can show what actually changed."""
    with_changes = [entry for entry in world.audit_logs if entry.changes]
    assert with_changes
    entry = with_changes[0]
    assert entry.changed_fields
    for field, change in entry.changes.items():
        assert set(change) == {"from", "to"}
        assert field in entry.changed_fields


def test_audit_entries_identify_who_and_when(world):
    for entry in world.audit_logs:
        assert entry.actor_id and entry.actor_label and entry.actor_role
        assert entry.occurred_at is not None
        assert entry.resource_type and entry.resource_id


def test_offline_devices_have_not_just_reported(world):
    """A device that is offline but was seen thirty seconds ago is a
    contradiction the monitoring screens would render as one."""
    offline = [d for d in world.devices if d.status == "OFFLINE"]
    for device in offline:
        assert (world.anchor - device.last_seen_at).total_seconds() > 3600
