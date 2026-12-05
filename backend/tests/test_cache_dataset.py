"""Redis caches the expensive aggregates, and the writes invalidate them: cache dataset."""

from __future__ import annotations

import pytest

from src.core.data import cache
from tests.patching import patch_package


@pytest.mark.cache
def test_a_generation_starts_somewhere_and_only_moves_forward():
    before = cache.generations("ticket")["ticket"]
    cache.bump("ticket")
    after = cache.generations("ticket")["ticket"]
    # Forward, so a key naming the old value can never be reached again — and
    # never backward, which would resurrect an entry the write invalidated.
    assert after == before + 1


@pytest.mark.cache
def test_one_read_covers_every_dataset_an_aggregate_depends_on():
    # The dashboard depends on eight. Eight round trips to Redis is most of
    # what the cache was saving, so this is one `MGET`.
    found = cache.generations("ticket", "order", "task")
    assert set(found) == {"ticket", "order", "task"}
    assert all(isinstance(value, int) for value in found.values())


@pytest.mark.cache
def test_an_aggregate_is_computed_once_and_then_read():
    calls: list[int] = []

    def producer():
        calls.append(1)
        return {"total": 41}

    payload = {"marker": "cache-test-once"}
    first = cache.aggregate("test:agg", payload, depends_on=("ticket",), producer=producer)
    second = cache.aggregate("test:agg", payload, depends_on=("ticket",), producer=producer)

    assert first == second == {"total": 41}
    # Once. A read-through cache that recomputes on a hit is not a cache.
    assert len(calls) == 1


@pytest.mark.cache
def test_a_write_to_a_dataset_it_depends_on_makes_it_recompute():
    answers = iter([{"total": 1}, {"total": 2}])
    payload = {"marker": "cache-test-invalidate"}

    def producer():
        return next(answers)

    first = cache.aggregate("test:agg", payload, depends_on=("ticket",), producer=producer)
    cache.bump("ticket")
    second = cache.aggregate("test:agg", payload, depends_on=("ticket",), producer=producer)

    assert first == {"total": 1}
    # The old entry is not deleted — it is unreachable, which is what makes the
    # invalidation atomic. A scan-and-delete leaves a window in which a request
    # that read before the write stores its answer after it.
    assert second == {"total": 2}


@pytest.mark.cache
def test_a_write_to_a_dataset_it_does_not_depend_on_leaves_it_alone():
    calls: list[int] = []

    def producer():
        calls.append(1)
        return {"total": 7}

    payload = {"marker": "cache-test-unrelated"}
    cache.aggregate("test:agg", payload, depends_on=("ticket",), producer=producer)
    cache.bump("device")
    cache.aggregate("test:agg", payload, depends_on=("ticket",), producer=producer)

    # The other direction, and the one that rots quietly: a dependency set too
    # wide turns the cache into a slower database.
    assert len(calls) == 1


@pytest.mark.cache
def test_two_different_questions_do_not_share_an_entry():
    calls: list[dict] = []

    def producer():
        calls.append({})
        return {"total": len(calls)}

    one = cache.aggregate(
        "test:agg", {"marker": "cache-a"}, depends_on=("ticket",), producer=producer
    )
    two = cache.aggregate(
        "test:agg", {"marker": "cache-b"}, depends_on=("ticket",), producer=producer
    )
    assert one != two


def test_the_producer_runs_when_there_is_no_cache_at_all(monkeypatch):
    """The promise the module opens with, on the aggregate path too.

    Not marked `cache`: this is the *no Redis* case, which is the default for
    this suite and the case a laptop runs in.
    """
    patch_package(monkeypatch, cache, "client", lambda: None)
    calls: list[int] = []

    def producer():
        calls.append(1)
        return {"total": 3}

    assert cache.aggregate("test:agg", {}, depends_on=("ticket",), producer=producer) == {
        "total": 3
    }
    assert cache.generations("ticket") == {"ticket": 0}
    # And bumping is a no-op rather than an error: a cache that cannot be
    # invalidated must not break the write that tried.
    cache.bump("ticket")
    assert len(calls) == 1
