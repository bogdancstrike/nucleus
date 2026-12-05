"""`--check` names every inconsistency it claims to, and each `--sync-*` mends it: seed check report."""

from __future__ import annotations

from tests.seed_check_support import (  # noqa: F401
    pytestmark,
    scratch,
    session,
)


def test_a_fresh_seed_has_nothing_to_report(session):
    from src.seed import runner

    assert runner.verify(session) == []
