"""The seed, checked without a database. — saved searches — seed saved searches."""

from __future__ import annotations

import pytest

from src.seed import catalog, runner
from src.seed.world import FULL
from tests.seed_support import SEED, scratch_database, world  # noqa: F401


def test_saved_searches_are_private_by_default(world):
    """§5: nothing is shared by accident, so most searches have no audience.

    Measured over the ones the generator *invents*. The six named list views
    are deliberately public — a views menu only its owner can see demonstrates
    nothing (§46) — and they are asserted as such here rather than left to
    swamp the property this test is about, which is that a saved search nobody
    decided to share is private.
    """
    deliberate = {name for name, *_rest in catalog.LIST_VIEWS}
    scopes = [
        search.scope for search in world.saved_searches if search.name not in deliberate
    ]
    assert set(scopes) <= {"PRIVATE", "SHARED", "PUBLIC"}
    assert scopes.count("PRIVATE") > scopes.count("PUBLIC")

    shipped = [search for search in world.saved_searches if search.name in deliberate]
    assert len(shipped) == len(catalog.LIST_VIEWS)
    # Public, and free of a condition tree: a tree cannot be drawn as facet
    # selects, so one here would be a view no list could show (§46).
    assert all(search.scope == "PUBLIC" for search in shipped)
    assert all(search.condition_tree is None for search in shipped)
    assert all(search.filters for search in shipped)


def test_only_shared_searches_have_members(world):
    """A share row on a private search is dead data the visibility query would
    then have to remember to ignore."""
    by_id = {str(search.id): search for search in world.saved_searches}
    for share in world.resource_shares:
        assert share.resource_type == "saved_search"
        owner_search = by_id[share.resource_id]
        assert owner_search.scope == "SHARED"


def test_a_share_never_grants_edit(world):
    """Editing and deleting belong to the owner alone (§5)."""
    assert all(share.permission == "VIEW" for share in world.resource_shares)


def test_nobody_is_a_member_of_their_own_search(world):
    by_id = {str(search.id): search for search in world.saved_searches}
    for share in world.resource_shares:
        assert share.user_id != by_id[share.resource_id].owner_id


def test_shares_are_unique_per_person_and_resource(world):
    keys = [(s.resource_type, s.resource_id, s.user_id) for s in world.resource_shares]
    assert len(keys) == len(set(keys))


def test_credentials_never_store_plaintext(world):
    for credential in world.api_credentials:
        assert credential.secret_hash.startswith("sha256$")
        assert len(credential.prefix) <= 12


def test_full_scale_meets_the_documented_volumes():
    """The numbers in docs/TODO.md, asserted rather than assumed."""
    world = runner.generate(scale=FULL, seed=SEED)
    counts = world.counts()
    for table, minimum in (
        ("organizations", 20), ("users", 150), ("projects", 50), ("tasks", 500),
        ("audit_logs", 1000), ("email_messages", 200), ("files", 100),
        ("background_jobs", 100), ("customers", 300), ("orders", 800),
    ):
        assert counts[table] >= minimum, f"{table}: {counts[table]} < {minimum}"
    assert world.total() > 10_000


@pytest.mark.database
def test_seed_writes_and_verifies(scratch_database, tmp_path):
    """A seeded installation is consistent — as `python -m src.seed` leaves it.

    `run` writes rows; two passes after it write the *bytes* those rows point
    at, and `verify` checks both. So the test performs both, as the command
    does — a seeded export whose file was never written is a download button
    that 404s, which is exactly the class of defect `verify` is here to catch.

    The stores are local and under `tmp_path`, so a scratch database's
    artefacts never reach the bucket a real installation shares.
    """
    from src.core.data.db import session_scope
    from src.core.files.storage import LocalStorage
    from src.seed import blobs
    from src.seed import exports as export_files

    store = LocalStorage(str(tmp_path / "objects"), secret="test", prefix="/files")

    runner.drop_schema(scratch_database)
    runner.bootstrap_schema(scratch_database)
    with session_scope() as session:
        runner.run(session, scale="small", seed=SEED)
        blobs.materialise(session, store)
        export_files.materialise(session, store)
        assert runner.verify(session) == [], runner.verify(session)
