# `backend/tests`

The pytest suite. Run it with `make test-backend-cov` (coverage gate 95 %), or
`pytest tests/test_x.py` for one module. Strategy and conventions:
[docs/testing/backend.md](../../docs/testing/backend.md).

## How the suite works

- **A real database, undone per test.** Tests marked `database` run against
  `TEST_DATABASE_URL` (the shared dev database). `undo_fixtures.py` records every
  statement a test issues (`undo_log.py`, `undo_sql.py`, `undo_keeping.py`) and,
  when the test ends, deletes the rows it inserted and restores the rows it
  changed (`undo_restore.py`). No test needs to clean up after itself, and a
  test that leaves an irreversible change fails.
- **Closed ports by default.** `conftest.py` points every dependency at a
  refused port, so the suite runs on a laptop with nothing installed; Redis and
  the database are opted into with `TEST_REDIS_URL` / `TEST_DATABASE_URL`.
- **Real personas.** `personas.py` and `persona_claims.py` sign in as the five
  seeded personas through the real users and roles, by patching token
  verification only.
- **Feature flags as shipped.** `_flags_as_shipped` makes every flag read as on
  unless the test itself changed it, so people toggling flags on the shared
  database do not fail the suite.

## Layout

| Path | Contents |
| --- | --- |
| `test_<area>_<scenario>.py` | Tests, at most 150 lines each, named for what they cover. |
| `<area>_support.py` | Fixtures and helpers shared by one area's test modules; a test module imports the fixtures it uses explicitly. |
| `conftest.py`, `undo_*.py`, `persona_claims.py`, `personas.py`, `patching.py` | Suite infrastructure (above); `patching.patch_package` patches a name everywhere a lazy facade re-exports it. |
| `chaos/` | Dependency failures: database, Redis, Keycloak, storage, LLM and websocket outages, edge-case requests. |
| `perf/` | Query budgets: how many SQL statements a list endpoint may issue. |
| `structure_ratchet.json` | Files still over the 150-line limit, which may only shrink (`test_structure.py`). |

## Guard tests worth knowing

- `test_structure.py`: module size limits and the ratchet.
- `test_layering.py`: layers import downward only; API modules never query and are always guarded.
- `test_package_docs.py`: every package under `src/` has a `docs.md`.
- `test_endpoint_map_*`, `test_feature_flags_map_*`: every endpoint is mapped, guarded and owned by a feature flag.
- `test_seed_determinism.py`: one seed builds one world.
