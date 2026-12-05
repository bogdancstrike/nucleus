"""Shared fixtures.

The default environment points every dependency at a closed port. That is
deliberate: the suite must run on a laptop with nothing installed, and a
dependency that is *refused* fails in a millisecond where one that is merely
absent costs a connect timeout per test. Tests that need a real database ask
for the `database` marker and are skipped without `TEST_DATABASE_URL`.
"""

from __future__ import annotations

import os

import pytest


#: A port nothing listens on, so connections are refused immediately.
_CLOSED = "127.0.0.1:1"

os.environ.setdefault("ENVIRONMENT", "test")
os.environ.setdefault("SERVICE_NAME", "platform-api-test")
os.environ.setdefault(
    "DATABASE_URL", os.getenv("TEST_DATABASE_URL", f"postgresql+psycopg2://t:t@{_CLOSED}/t")
)
# Off by default, for the reason above: a closed Redis costs a connect timeout
# on the first call and then disables itself, but "then" is one test late.
#
# `TEST_REDIS_URL` turns it on for the tests that assert the *caching* — which
# cannot be asserted against a cache that is switched off, and which are marked
# `cache` and skipped without it. The same shape as `TEST_DATABASE_URL`.
os.environ.setdefault("CACHE_ENABLED", "true" if os.getenv("TEST_REDIS_URL") else "false")
if os.getenv("TEST_REDIS_URL"):
    os.environ.setdefault("REDIS_URL", os.environ["TEST_REDIS_URL"])
os.environ.setdefault("KEYCLOAK_INTERNAL_URL", f"http://{_CLOSED}")
os.environ.setdefault("ALLOWED_ORIGINS", "http://localhost:5174")
os.environ.setdefault("ENABLE_TRACING", "false")


@pytest.fixture(scope="session")
def app():
    from src.bootstrap import create_application
    from src.core.http.errors import ConflictError

    application = create_application()
    application.config.update(TESTING=True)

    # Registered here rather than inside the test that uses it: Flask refuses
    # new routes once an application has served its first request, and the app
    # is built once for the whole session.
    @application.get("/__error_probe")
    def _error_probe():
        raise ConflictError("already exists", details={"id": "42"})

    return application


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture(scope="session")
def has_database() -> bool:
    return bool(os.getenv("TEST_DATABASE_URL"))


@pytest.fixture(scope="session")
def engine(has_database):
    """The configured engine, for the few tests that talk to the schema itself."""
    if not has_database:
        pytest.skip("set TEST_DATABASE_URL to run tests that need PostgreSQL")
    from src.core.data.db import get_engine

    return get_engine()


@pytest.fixture(autouse=True)
def _skip_without_database(request, has_database):
    if request.node.get_closest_marker("database") and not has_database:
        pytest.skip("set TEST_DATABASE_URL to run tests that need PostgreSQL")
    if request.node.get_closest_marker("cache") and not os.getenv("TEST_REDIS_URL"):
        pytest.skip("set TEST_REDIS_URL to run tests that need Redis")


# The undo log's fixtures and the flag gate's, and the persona claims, live in
# their own modules; importing them here is what registers them for every test.
from tests.persona_claims import PERSONA_NAMES, persona_claims  # noqa: E402,F401
from tests.undo_fixtures import (  # noqa: E402,F401
    _flags_as_shipped,
    _remove_what_the_test_created,
    _undo_log,
    pytest_terminal_summary,
)
