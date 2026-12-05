"""The seed, checked without a database: seed determinism personas."""

from __future__ import annotations

from src.seed import runner
from src.seed.identity import PERSONA_DOMAIN, PERSONAS
from src.seed.world import SMALL
from tests.seed_support import SEED, world  # noqa: F401


def test_the_same_seed_produces_the_same_graph():
    """Stable ids are the point: a screenshot, a bookmark or a URL in a ticket
    only survives a reseed if the ids do."""
    first = runner.generate(scale=SMALL, seed=SEED)
    second = runner.generate(scale=SMALL, seed=SEED)

    assert [u.id for u in first.users] == [u.id for u in second.users]
    assert [u.email for u in first.users] == [u.email for u in second.users]
    assert [p.code for p in first.projects] == [p.code for p in second.projects]
    assert [t.reference for t in first.tasks] == [t.reference for t in second.tasks]


def test_a_different_seed_produces_a_different_graph():
    other = runner.generate(scale=SMALL, seed=SEED + 1)
    baseline = runner.generate(scale=SMALL, seed=SEED)
    assert [u.id for u in other.users] != [u.id for u in baseline.users]


def test_timestamps_are_relative_to_the_run(world):
    """Dates are offsets from an anchor taken at generation time, so a dataset
    seeded today looks like it was made today."""
    assert all(user.created_at <= world.anchor for user in world.users)
    recent = [log for log in world.system_logs if log.logged_at > world.anchor.replace(year=world.anchor.year - 1)]
    assert recent, "system logs should sit in the recent past, not a fixed year"


def test_realm_personas_exist_with_the_keycloak_emails(world):
    """`core/auth.py` matches a token to a profile by subject, then by email.
    If these drift from the realm export, signing in provisions an empty
    profile beside the seeded one instead of adopting it."""
    emails = {user.email for user in world.users}
    for username, *_rest in PERSONAS:
        assert f"{username}@{PERSONA_DOMAIN}" in emails


def test_personas_carry_every_role(world):
    assert set(world.personas) == {
        "ADMINISTRATOR", "MANAGER", "OPERATOR", "ANALYST", "VIEWER",
    }


def test_personas_share_one_organization(world):
    """They live together so the org a reviewer opens is the populated one."""
    orgs = {persona.organization_id for persona in world.personas.values()}
    assert len(orgs) == 1


def test_personas_own_personal_data(world):
    """An empty dashboard on the account everyone signs in as looks like a bug."""
    persona_ids = {persona.id for persona in world.personas.values()}
    assert any(d.owner_id in persona_ids for d in world.dashboards)
    assert any(s.owner_id in persona_ids for s in world.saved_searches)
    assert any(f.user_id in persona_ids for f in world.favorites)
    assert any(n.user_id in persona_ids for n in world.notifications)


def test_every_reference_points_at_something_built(world):
    users = {u.id for u in world.users}
    projects = {p.id for p in world.projects}
    organizations = {o.id for o in world.organizations}
    dashboards = {d.id for d in world.dashboards}
    threads = {t.id for t in world.email_threads}

    for task in world.tasks:
        assert task.project_id in projects
        assert task.assignee_id is None or task.assignee_id in users
    for project in world.projects:
        assert project.organization_id in organizations
        assert project.owner_id is None or project.owner_id in users
    for widget in world.dashboard_widgets:
        assert widget.dashboard_id in dashboards
    for message in world.email_messages:
        assert message.thread_id in threads
    for entry in world.audit_logs:
        assert entry.actor_id in users


def test_self_references_point_backwards(world):
    """Parents are emitted before children, which is what lets the rows insert
    without deferring the constraint."""
    for collection, key in (
        (world.tasks, "parent_id"),
        (world.comments, "parent_id"),
        (world.folders, "parent_id"),
        (world.departments, "parent_id"),
        (world.email_messages, "in_reply_to"),
    ):
        seen: set = set()
        for row in collection:
            parent = getattr(row, key)
            assert parent is None or parent in seen, f"{key} points forward"
            seen.add(row.id)


def test_nobody_manages_themselves(world):
    assert all(user.manager_id != user.id for user in world.users)


def test_denormalised_task_counts_are_true(world):
    actual: dict = {}
    for task in world.tasks:
        actual[task.project_id] = actual.get(task.project_id, 0) + 1
    for project in world.projects:
        assert project.task_count == actual.get(project.id, 0)
