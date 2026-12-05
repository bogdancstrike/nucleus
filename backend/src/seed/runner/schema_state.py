"""The schema's state: revision stamp, dropping it, and whether it is seeded."""

from __future__ import annotations

from pathlib import Path


def stamp_head(engine) -> str | None:
    """Record that this database is at the latest revision, if it is not yet.

    Only when the version table is *absent or empty*: stamping a database that
    is behind would tell Alembic a migration has run when it has not, which is
    the one lie that turns a pending upgrade into a silent corruption. Returns
    the revision recorded, or `None` when there was already one.
    """
    from alembic import command
    from alembic.config import Config as AlembicConfig
    from alembic.runtime.migration import MigrationContext

    with engine.connect() as connection:
        if MigrationContext.configure(connection).get_current_heads():
            return None

    root = Path(__file__).resolve().parents[3]
    config = AlembicConfig(str(root / "alembic.ini"))
    config.set_main_option("script_location", str(root / "migrations"))
    # *This* database, which is not always the configured one: the migration
    # test builds a scratch database and stamps that. Without this the stamp
    # landed on whatever `DATABASE_URL` pointed at, which is the one mistake
    # in this area that is invisible until an upgrade skips a revision.
    config.set_main_option("sqlalchemy.url", engine.url.render_as_string(hide_password=False))
    command.stamp(config, "head")

    with engine.connect() as connection:
        heads = MigrationContext.configure(connection).get_current_heads()
    return heads[0] if heads else None


def drop_schema(engine) -> None:
    """Empty the database — including tables the model no longer declares.

    Reflected rather than model-driven. A model that has been *deleted* leaves
    its table behind, and that table's foreign keys still point at
    `organizations`; a metadata-only `drop_all` then fails on the parent it
    cannot drop and the database is left half-dropped. Not hypothetical —
    removing `SavedView` (§46) did exactly this to `--reset`.
    """
    from sqlalchemy import MetaData

    reflected = MetaData()
    reflected.reflect(bind=engine)
    reflected.drop_all(engine)


def is_seeded(session) -> bool:
    """True when the database already holds a dataset.

    Checked on `users` rather than on row counts everywhere: the seed is
    all-or-nothing, so one populated table means the rest are too.
    """
    from sqlalchemy import func, select

    from src.models.identity import User

    return bool(session.scalar(select(func.count()).select_from(User)))
