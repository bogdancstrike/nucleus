"""Shared fixtures and helpers for the migrations tests."""

from __future__ import annotations

import os
from urllib.parse import urlsplit, urlunsplit

import pytest
from sqlalchemy import create_engine, text


#: The revision that creates everything. There is exactly one, by construction.
BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _config(url: str):
    """Alembic pointed at one database, with this repository's scripts."""
    from alembic.config import Config as AlembicConfig

    config = AlembicConfig(os.path.join(BACKEND, "alembic.ini"))
    config.set_main_option("script_location", os.path.join(BACKEND, "migrations"))
    # The same override the deployment uses (`-x url=…`), so the test exercises
    # the path `env.py` actually offers rather than a private hook.
    config.cmd_opts = type("Opts", (), {"x": [f"url={url}"]})()
    return config


@pytest.fixture()
def scratch(has_database):
    """An empty database, created for one test and dropped after it.

    `CREATE DATABASE` cannot run inside a transaction, hence the autocommit
    connection; and it cannot run against the database being created, hence
    connecting to the configured one first.
    """
    if not has_database:
        pytest.skip("set TEST_DATABASE_URL to run tests that need PostgreSQL")

    from src.config import Config

    parts = urlsplit(Config.DATABASE_URL)
    # Per process: two suites running at once (a developer and CI, or two
    # agents) must not drop each other's database mid-test.
    name = f"nucleus_migrations_check_{os.getpid()}"
    url = urlunsplit(parts._replace(path=f"/{name}"))

    admin = create_engine(Config.DATABASE_URL, isolation_level="AUTOCOMMIT")
    with admin.connect() as connection:
        connection.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
        connection.execute(text(f'CREATE DATABASE "{name}"'))
    try:
        yield url
    finally:
        with admin.connect() as connection:
            connection.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
        admin.dispose()


def _differences(url: str) -> list:
    """What autogenerate would still write, which must be nothing."""
    from alembic.autogenerate import compare_metadata
    from alembic.migration import MigrationContext

    from src.models import Base

    engine = create_engine(url)
    try:
        with engine.connect() as connection:
            context = MigrationContext.configure(
                connection,
                opts={"compare_type": True, "compare_server_default": True},
            )
            return compare_metadata(context, Base.metadata)
    finally:
        engine.dispose()
