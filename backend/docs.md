# `backend/`

The platform's API: one Flask process (Flask-RESTX under the QF framework) that
serves every `/platform/...` endpoint the frontend calls, backed by PostgreSQL,
Redis, MinIO object storage and Keycloak for sign-in. It also carries the seed
that builds the demo dataset, the schema migrations and the test suite.

Design documents: [docs/architecture/backend](../docs/architecture/backend/) (one page per area).

## What lives here

| Path | What it holds |
| --- | --- |
| [`src/`](src/docs.md) | The application: `api` (HTTP adapters) → `services` (business rules) → `core` (shared infrastructure) and `models` (tables); `seed` builds data; `config` reads the environment. |
| [`maps/`](maps/docs.md) | `endpoint.json`, the declaration of every endpoint: URL, method, handler, request model. |
| [`migrations/`](migrations/docs.md) | Alembic revisions; the target schema is the ORM metadata in `src/models`. |
| [`tests/`](tests/docs.md) | The pytest suite: unit, API and end-to-end flows against a real database, plus chaos and query-budget suites. |
| `main.py`, `wsgi.py`, `gunicorn.conf.py` | Process entry points: local run, the WSGI app, and gunicorn (gevent workers) settings. |
| `config.py` | The settings object QF loads onto `app.config` (re-exports `src.config.Config`). |
| `Dockerfile`, `requirements.txt`, `alembic.ini`, `pytest.ini` | Build, dependencies, migration and test configuration. |

## How a request flows

1. QF mounts the handler named in `maps/endpoint.json`; `src/bootstrap.py` has verified the map first.
2. A guard from `src/core/auth` authenticates the bearer token against Keycloak and checks the permission.
3. The handler in `src/api/<area>` reads the body and calls `src/services/<area>`.
4. The service validates with `src/core/utils` cleaners, queries through `src/core/data`, writes the audit trail (`src/core/audit`) and returns plain data.
5. Errors raised anywhere are `src/core/http/errors` types, answered as one JSON shape.

## Working on it

- `make test-backend-cov`: the full suite with coverage (gate: 95 %).
- `python -m src.api.endpoint_map`: validates the endpoint map.
- `python -m src.seed --help`: seeding and the idempotent `--sync-*` repairs.
- Structure rules enforced by tests: every module ≤ 150 lines (`tests/test_structure.py`), layers import downward only (`tests/test_layering.py`), and every package has a `docs.md` (`tests/test_package_docs.py`).
