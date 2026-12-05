"""Alembic: the schema is versioned, and the version is the models': migrations upgrade."""

from __future__ import annotations

import re

import pytest
from sqlalchemy import create_engine, inspect

from tests.migrations_support import _config, _differences, scratch  # noqa: F401

pytestmark = [
    pytest.mark.database,
    # `compare_metadata` sorts the tables to compare them and says so when it
    # cannot: users → departments → users is a real cycle, and it is the one
    # the initial revision closes with `ADD CONSTRAINT` after the tables. The
    # warning is about the sort, not about the schema.
    pytest.mark.filterwarnings("ignore:Cannot correctly sort tables:Warning"),
]


def test_upgrade_head_builds_the_schema_the_models_describe(scratch):
    from alembic import command

    command.upgrade(_config(scratch), "head")

    # Alembic's own comparison, which is the one that matters: anything in
    # this list is something `--autogenerate` would write into the next
    # revision, which means the database and the models differ.
    differences = _differences(scratch)
    assert differences == [], differences


def test_every_table_the_orm_maps_exists_after_the_upgrade(scratch):
    """The same claim from the other side, in case a comparison is too clever.

    `compare_metadata` is a library call; this is a count of tables. If the
    two ever disagreed, the honest reading is that the library was configured
    to ignore something.
    """
    from alembic import command

    from src.models import Base

    command.upgrade(_config(scratch), "head")

    engine = create_engine(scratch)
    try:
        present = set(inspect(engine).get_table_names())
    finally:
        engine.dispose()

    mapped = set(Base.metadata.tables)
    assert mapped <= present, mapped - present
    # And nothing else, apart from Alembic's own bookkeeping.
    assert present - mapped == {"alembic_version"}


def test_downgrade_leaves_an_empty_database(scratch):
    from alembic import command

    config = _config(scratch)
    command.upgrade(config, "head")
    command.downgrade(config, "base")

    engine = create_engine(scratch)
    try:
        present = set(inspect(engine).get_table_names())
    finally:
        engine.dispose()

    # Alembic keeps its version table; nothing of ours survives.
    assert present <= {"alembic_version"}, present


def test_the_history_is_linear_and_reversible():
    """One head, and every revision can be undone.

    Two heads means `upgrade head` has two answers. A revision with an empty
    `downgrade` means the version before it is unreachable, which is the state
    in which nobody applies the migration at all.
    """
    from alembic.script import ScriptDirectory

    scripts = ScriptDirectory.from_config(_config("postgresql+psycopg2://unused/unused"))

    assert len(scripts.get_heads()) == 1, scripts.get_heads()
    revisions = list(scripts.walk_revisions())
    assert revisions, "no migrations at all"
    for revision in revisions:
        source = open(revision.path, encoding="utf-8").read()
        body = source.split("def downgrade()", 1)[1]
        if "op." in body:
            continue
        # One exemption, and it has to be argued: a revision that *removes*
        # something already dead has no previous state worth restoring, and
        # recreating it can even block the revision below from running. It
        # says so in a module-level `IRREVERSIBLE`, with a reason long enough
        # to be one.
        claim = re.search(r'IRREVERSIBLE\s*=\s*\(?\s*(.+?)\)?\n\n', source, re.S)
        assert claim, f"{revision.revision} cannot be undone and does not say why"
        assert len(claim.group(1)) > 80, f"{revision.revision}'s reason is not one"


def test_the_seeds_create_all_and_the_migration_agree_on_the_naming_convention():
    """A constraint the migration names differently is a migration that runs
    on one database and fails on the next.

    The convention lives in `models/base.py`; this asserts the revision uses
    `op.f(...)` — Alembic's way of saying "this name came from the convention"
    — rather than letting PostgreSQL invent one.
    """
    from alembic.script import ScriptDirectory

    scripts = ScriptDirectory.from_config(_config("postgresql+psycopg2://unused/unused"))
    initial = list(scripts.walk_revisions())[-1]
    source = open(initial.path, encoding="utf-8").read()

    assert "op.f('pk_organizations')" in source
    # A foreign key that is not in a cycle keeps its name inline.
    assert "op.f('fk_tasks_project_id_projects')" in source
    # The eleven that close the users → departments → users cycle are added
    # after the tables, by name, because no CREATE TABLE could carry them.
    assert "op.create_foreign_key(\n        'fk_users_department_id_departments'" in source
