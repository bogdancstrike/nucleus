# `src/seed`

The demo dataset, built deterministically, and the repairs that keep an
existing database current without reseeding it. Run as `python -m src.seed`
(see `--help`); the compose stack's `seed` service runs it once and writes
nothing when the database already holds data.

Design and rationale: [docs/architecture/backend/runner.md](../../../docs/architecture/backend/runner.md).

## How a seed run works

1. `cli/` parses the command: a full seed, `--reset`, `--check`, or one of the `--sync-*` repairs.
2. `runner/writing.py` generates a `world/World` in memory from one random seed, anchored to "now" (`support/` holds the seeded randomness and helpers).
3. The domain builders (`identity/`, `business/`, `planning/`, `records_analytics/`, `content/`, `collab/`, `decisions/`, `workflows/`, `knowledge/`, `operations/`, `personal/`, …) each add their part, drawing names and values from `catalog/`.
4. The world is written in dependency order (`runner/schema.py`, `schema.py`), then `runner/checks/` verifies it.
5. `runner/repairs/` holds the idempotent `--sync-*` repairs, each bringing one area of an older database up to the current shape.

The same seed always builds the same world: `tests/test_seed_determinism.py`
digests it under two different `PYTHONHASHSEED`s.

## Root modules

Loose modules here seed the smaller features that do not need a package:
assistant conversations, developer-portal examples, onboarding progress,
report documents and their blocks, insights, dashboard-period repairs, and
`schema.py` (bringing an existing database up to the model additively).
