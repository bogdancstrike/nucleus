# `backend/migrations`

Alembic schema migrations. `env.py` takes the database URL from `Config` (one
setting shared with the app, the seed and the tests; `-x url=…` overrides it)
and uses the ORM metadata from `src.models` as the target, so
`alembic revision --autogenerate` compares the live database with the models.

| Path | Contents |
| --- | --- |
| `env.py` | Where a migration gets its database and target schema. |
| `script.py.mako` | The template new revisions start from. |
| `versions/` | One file per revision, named `YYYYMMDD_HHMM_<what it does>.py`, oldest first. The first (`the_schema_the_models_describe`) is the baseline; later ones are additive. |

`tests/test_migrations_*` check that the revision chain is linear and that
upgrading reaches the schema the models describe. The seed stamps the head
revision on a database it builds (`src/seed/runner/schema_state.py`).
