"""The seed's random source (`Rng`), and the small text helpers it is used with."""

from __future__ import annotations

import hashlib
import random
import re
import unicodedata
from datetime import datetime
from typing import Iterable, Sequence, TypeVar
from uuid import UUID

from src.seed.support.time_draws import TimeDraws

T = TypeVar("T")


_SLUG_STRIP = re.compile(r"[^a-z0-9]+")


class Rng(TimeDraws):
    """A seeded random source with the vocabulary a data generator wants.

    Wraps `random.Random` rather than the module-global, so seeding one part of
    the generator cannot be perturbed by anything else that happens to call
    `random` — including a library doing it at import time.
    """

    __slots__ = ("_random", "anchor", "seed")

    def __init__(self, seed: int, anchor: datetime) -> None:
        self.seed = seed
        self.anchor = anchor
        self._random = random.Random(seed)

    def derive(self, label: str) -> Rng:
        """An independent stream, named.

        Lets one section of the seed change without shifting every value in the
        sections after it — otherwise adding one customer renames every user.
        """
        digest = hashlib.sha256(f"{self.seed}:{label}".encode()).digest()
        return Rng(int.from_bytes(digest[:8], "big"), self.anchor)

    # ── identity ─────────────────────────────────────────────────────────

    def uuid(self) -> UUID:
        """A version-4 UUID drawn from the seeded stream, not from urandom."""
        return UUID(int=self._random.getrandbits(128), version=4)

    # ── choice ───────────────────────────────────────────────────────────

    def pick(self, options: Sequence[T]) -> T:
        return self._random.choice(options)

    def sample(self, options: Sequence[T], k: int) -> list[T]:
        k = max(0, min(k, len(options)))
        return self._random.sample(list(options), k)

    def shuffled(self, options: Iterable[T]) -> list[T]:
        items = list(options)
        self._random.shuffle(items)
        return items

    def weighted(self, choices: Sequence[tuple[T, float]]) -> T:
        """Pick by weight — the reason statuses look like a real backlog.

        Uniformly random statuses give every column of a kanban the same
        height, which is the one thing no real board ever looks like.
        """
        values = [value for value, _ in choices]
        weights = [weight for _, weight in choices]
        return self._random.choices(values, weights=weights, k=1)[0]

    def chance(self, probability: float) -> bool:
        return self._random.random() < probability

    def maybe(self, value: T, probability: float = 0.8) -> T | None:
        """`value` most of the time, `None` the rest.

        Deliberate holes in the data: a template whose every column is populated
        never exercises the empty states, the "—" placeholders or the
        `is empty` filter, and those are exactly what break in production.
        """
        return value if self.chance(probability) else None

    # ── numbers ──────────────────────────────────────────────────────────

    def integer(self, low: int, high: int) -> int:
        return self._random.randint(low, high)

    def money(self, low: float, high: float, *, step: int = 50) -> float:
        raw = self._random.uniform(low, high)
        return float(round(raw / step) * step)

    def decimal(self, low: float, high: float, *, places: int = 2) -> float:
        return round(self._random.uniform(low, high), places)

    def spread(self, total: int, buckets: int) -> list[int]:
        """Split `total` into `buckets` positive-ish parts that sum exactly."""
        if buckets <= 0:
            return []
        cuts = sorted(self._random.randint(0, total) for _ in range(buckets - 1))
        edges = [0, *cuts, total]
        return [edges[i + 1] - edges[i] for i in range(buckets)]


def slugify(value: str, *, limit: int = 80) -> str:
    normalised = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return _SLUG_STRIP.sub("-", normalised.lower()).strip("-")[:limit] or "item"


def initials_of(name: str) -> str:
    parts = [part for part in name.split() if part]
    return "".join(part[0] for part in parts[:2]).upper() or "?"
