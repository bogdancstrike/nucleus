"""The fixtures that undo exactly what each test wrote, and keep the flag gate as shipped.

Registered for every test by being imported into `conftest`.
"""

from __future__ import annotations

import pytest

from tests.patching import patch_package


def pytest_terminal_summary(terminalreporter):
    from tests.undo_log import LOG

    if LOG.metadata is not None:
        terminalreporter.write_line(
            f"undo log: removed {LOG.swept} rows the suite inserted, put back {LOG.restored} it "
            f"changed; {len(LOG.leftovers)} could not be undone"
            + (": " + "; ".join(LOG.leftovers[:5]) if LOG.leftovers else "")
        )


@pytest.fixture(scope="session")
def _undo_log(has_database):
    """Listen to this process's statements once per session.

    Whatever is written outside a test — by a module- or session-scoped
    fixture — is undone when the session ends: a fixture's rows outlive the
    test that first asked for them, but not the run.
    """
    if not has_database:
        yield None
        return
    from sqlalchemy import event
    from sqlalchemy.engine import Engine

    import src.models as models
    from src.core.data.db import get_engine
    from tests.undo_log import LOG

    engine = get_engine()
    LOG.begin_session(engine.url, models.Base.metadata)
    event.listen(Engine, "before_cursor_execute", LOG.before)
    event.listen(Engine, "after_cursor_execute", LOG.after)
    try:
        yield engine
    finally:
        event.remove(Engine, "before_cursor_execute", LOG.before)
        event.remove(Engine, "after_cursor_execute", LOG.after)
        LOG.undo(engine, LOG.outside)
        LOG.active = False


@pytest.fixture(autouse=True)
def _remove_what_the_test_created(_undo_log):
    """Delete the rows this test inserted and put back the rows it changed.

    Runs for every test rather than being opted into: cleanup somebody has to
    remember is cleanup that stops happening. Autouse and function-scoped, so
    it starts before the test's own function fixtures and finishes after their
    teardown.
    """
    engine = _undo_log
    if engine is None:
        yield
        return
    from tests.undo_log import LOG

    LOG.start()
    try:
        yield
    finally:
        window = LOG.stop()
        refused = LOG.undo(engine, window) if window else []
        assert not refused, (
            "the test left the database in a state its undo could not reverse "
            "(usually a seeded row now pointing at a row the test created): " + "; ".join(refused)
        )


@pytest.fixture(autouse=True)
def _flags_as_shipped(_undo_log, monkeypatch):
    """Every feature flag reads as on — unless this test changed it.

    The flag gate (`core/runtime/features`) reads the shared database, where people
    switch features off on purpose (that is what a flag is for, and the UI
    audits toggle every one). A suite that obeyed those switches would fail
    whenever somebody was using the flags screen. So a flag row this test did
    not write reads as shipped — on, everyone, no targeting — and one it did
    write (through the API, or by inserting it) reads exactly as stored. Tests
    that drive the gate directly patch `features.snapshot` themselves.
    """
    if _undo_log is None:
        yield
        return
    from dataclasses import fields, replace

    from src.core.runtime import features
    from tests.undo_log import LOG

    real = features._read_rows

    def as_shipped():
        states = as_shipped.source()
        window = LOG.current
        touched = {key[0] for table, key in [*window.original, *window.inserted] if table == "feature_flags"}
        mine: set[str] = set()
        if touched:
            from sqlalchemy import select

            from src.core.data.db import session_scope
            from src.models.platform import FeatureFlag

            with session_scope() as session:
                mine = set(session.scalars(select(FeatureFlag.key).where(
                    FeatureFlag.id.in_([__import__("uuid").UUID(t) for t in touched]))))
        names = {f.name for f in fields(next(iter(states.values())))} if states else set()
        on = {"enabled": True, "rollout_percentage": 100}
        on.update({name: () for name in names if name.startswith("target_")})
        return {key: state if key in mine else replace(state, **on) for key, state in states.items()}

    as_shipped.source = real  # what the database holds; a test may swap it
    patch_package(monkeypatch, features, "_read_rows", as_shipped)
    patch_package(monkeypatch, features, "_snapshot", None)
    yield
    features._snapshot = None


