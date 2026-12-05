"""Small pure-ish helpers whose failure modes the HTTP tests never reach: core units cache."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

import pytest

from tests.patching import patch_package
from tests.core_units_support import broken_cache  # noqa: F401


def test_iso_writes_utc_with_a_z_and_dates_plainly():
    from src.core.utils.clock import iso

    assert iso(None) is None
    assert iso(date(2030, 1, 2)) == "2030-01-02"
    assert iso(datetime(2030, 1, 2, 3, 4, 5)) == "2030-01-02T03:04:05Z"
    plus_two = datetime(2030, 1, 2, 5, 0, tzinfo=UTC) + timedelta(0)
    assert iso(plus_two).endswith("Z")


def test_parse_accepts_iso_and_refuses_nonsense():
    from src.core.utils.clock import parse

    assert parse(None) is None
    assert parse("") is None
    assert parse("not a time") is None
    assert parse("2030-01-02T03:04:05Z") == datetime(2030, 1, 2, 3, 4, 5, tzinfo=UTC)
    # A naive time is read as UTC rather than as the server's local zone.
    assert parse("2030-01-02T03:04:05").tzinfo is UTC


@pytest.mark.parametrize(
    "preset",
    [
        "today",
        "yesterday",
        "last_7_days",
        "last_30_days",
        "last_90_days",
        "current_month",
        "previous_month",
        "current_year",
        "previous_year",
        None,
        "something-unknown",
    ],
)
def test_every_named_range_runs_forwards(preset):
    from src.core.utils.clock import previous_period, resolve_range

    start, end = resolve_range(preset)
    assert start < end
    before_start, before_end = previous_period(start, end)
    assert before_end == start
    assert before_end - before_start == end - start


def test_a_custom_range_uses_what_it_was_given_and_falls_back_otherwise():
    from src.core.utils.clock import resolve_range

    start, end = resolve_range("custom", "2030-01-01", "2030-02-01")
    assert (start.year, start.month, end.month) == (2030, 1, 2)
    fallback_start, fallback_end = resolve_range("custom", "garbage", None)
    assert fallback_end - fallback_start == timedelta(days=30)


def test_previous_month_ends_where_this_month_starts():
    from src.core.utils.clock import resolve_range

    start, end = resolve_range("previous_month")
    assert end.day == 1 and start.day == 1
    year_start, year_end = resolve_range("previous_year")
    assert year_end.year - year_start.year == 1


def test_a_broken_cache_reads_as_a_miss_and_writes_as_nothing(broken_cache):
    cache = broken_cache
    assert cache.get_json("k") is None
    cache.set_json("k", {"a": 1})  # does not raise
    assert cache.generations("ticket", "ticket", "order") == {"ticket": 0, "order": 0}
    cache.bump("ticket")  # does not raise
    assert cache.invalidate("anything") == 0
    assert cache.incr("counter") == 0
    report = cache.health()
    assert report["status"] == "unavailable" and "went away" in report["error"]
    calls = []
    assert cache.cached("p", {"x": 1}, lambda: calls.append(1) or "fresh") == "fresh"
    assert calls == [1]


def test_no_cache_at_all_still_answers(monkeypatch):
    from src.core.data import cache

    patch_package(monkeypatch, cache, "client", lambda: None)
    assert cache.generations() == {}
    assert cache.generations("a") == {"a": 0}
    assert cache.get_json("k") is None
    cache.set_json("k", 1)
    cache.bump("a")
    assert cache.invalidate("p") == 0
    assert cache.incr("c") == 0
    assert cache.health()["latency_ms"] is None


def test_an_unreachable_redis_disables_the_cache_once(monkeypatch):
    """One failed connect switches caching off rather than costing a timeout per call."""
    from src.config import Config
    from src.core.data import cache

    monkeypatch.setattr(Config, "CACHE_ENABLED", True)
    monkeypatch.setattr(Config, "REDIS_URL", "redis://127.0.0.1:1/0")
    patch_package(monkeypatch, cache, "_client", None)
    patch_package(monkeypatch, cache, "_unavailable", False)
    assert cache.client() is None
    assert cache._unavailable is True
    assert cache.client() is None
