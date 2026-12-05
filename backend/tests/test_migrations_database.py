"""Alembic: the schema is versioned, and the version is the models': migrations database."""

from __future__ import annotations

import pytest
from sqlalchemy import create_engine

from tests.migrations_support import _config, _differences, scratch  # noqa: F401

pytestmark = [
    pytest.mark.database,
    # `compare_metadata` sorts the tables to compare them and says so when it
    # cannot: users → departments → users is a real cycle, and it is the one
    # the initial revision closes with `ADD CONSTRAINT` after the tables. The
    # warning is about the sort, not about the schema.
    pytest.mark.filterwarnings("ignore:Cannot correctly sort tables:Warning"),
]


def test_a_database_built_from_the_models_is_recorded_as_being_at_head(scratch):
    """The baseline problem, which is how migrations usually first go wrong.

    A first `docker compose up` builds the schema from the models, because
    needing two commands to get a working stack is a worse first five minutes
    than owning a version table. But a database that has every table and no
    recorded revision is a database Alembic believes is empty — and the first
    `make migrate` on it then tries to create all fifty-seven tables. So the
    seed stamps what it built.
    """
    from alembic.script import ScriptDirectory
    from sqlalchemy import create_engine

    from src.models import Base
    from src.seed import runner

    engine = create_engine(scratch)
    try:
        Base.metadata.create_all(engine)
        stamped = runner.stamp_head(engine)

        head = ScriptDirectory.from_config(_config(scratch)).get_current_head()
        assert stamped == head

        # And nothing to migrate: what `create_all` built is what the
        # revisions describe, which is the same claim as the first test in
        # this file, reached the other way round.
        assert _differences(scratch) == []
    finally:
        engine.dispose()


def test_a_stamp_never_overwrites_a_revision_the_database_already_carries(scratch):
    """Stamping is a record, not a decision.

    Stamping a database that is *behind* would say a migration has run when it
    has not, and the next upgrade would skip it — the one lie in this area that
    turns a pending change into missing columns nobody notices until a query
    fails. So it only ever writes into an empty version table.
    """
    from alembic import command
    from sqlalchemy import create_engine

    from src.models import Base
    from src.seed import runner

    engine = create_engine(scratch)
    try:
        Base.metadata.create_all(engine)
        assert runner.stamp_head(engine) is not None
        # Second time: already recorded, so nothing to do.
        assert runner.stamp_head(engine) is None

        # And a database deliberately parked at `base` is left there.
        command.stamp(_config(scratch), "base")
        assert runner.stamp_head(engine) is not None  # base is an empty table
    finally:
        engine.dispose()
