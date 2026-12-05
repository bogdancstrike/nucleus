"""The generated seed world is a function of its seed alone (§seed).

Generation runs in a fresh interpreter per hash seed: `hash()` of a string is
salted per process, so anything that leans on it (or on set order) shows up as
two different digests for one seed. The clock is frozen, since the world is
anchored to "now". No database: the world is built in memory and digested.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]

DIGEST = """
import datetime as dt, hashlib
from unittest import mock
import src.seed.runner.writing as writing
from src.seed.world import SCALES
fixed = dt.datetime(2026, 6, 1, 12, 0, tzinfo=dt.timezone.utc)
with mock.patch.object(writing, "now", lambda: fixed):
    world = writing.generate(scale=SCALES["small"], seed=20260101)
digest = hashlib.sha256()
for name, rows in sorted(vars(world).items()):
    if not isinstance(rows, list):
        continue
    for row in rows:
        columns = getattr(getattr(row, "__table__", None), "columns", None)
        if columns is None:
            digest.update(repr(row).encode())
        else:
            digest.update(repr(sorted((c.key, repr(getattr(row, c.key, None))) for c in columns)).encode())
print(world.total(), digest.hexdigest())
"""


def _digest(hash_seed: str) -> str:
    env = {**os.environ, "PYTHONHASHSEED": hash_seed, "ENVIRONMENT": "test"}
    done = subprocess.run(
        [sys.executable, "-c", DIGEST], cwd=BACKEND, env=env, capture_output=True, text=True, timeout=120
    )
    assert done.returncode == 0, done.stderr[-2000:]
    return done.stdout.strip().splitlines()[-1]


def test_one_seed_builds_one_world_whatever_the_interpreter_salts_hashes_with():
    first, second = _digest("1"), _digest("2")
    assert first == second, "the seed world depends on PYTHONHASHSEED (hash() of a str, or set order)"
    total, _ = first.split()
    assert int(total) > 1000
