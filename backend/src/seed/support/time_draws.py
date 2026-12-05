"""Drawing moments in time for the seed: in the past, recent, ahead, during working hours."""

from __future__ import annotations

import random
from datetime import datetime, timedelta


class TimeDraws:
    """The time half of `Rng`: every moment is relative to the seed's anchor."""

    __slots__ = ()
    _random: random.Random
    anchor: datetime

    def ago(self, *, days_min: int = 0, days_max: int = 365) -> datetime:
        """A moment in the past, uniformly."""
        seconds = self._random.randint(days_min * 86_400, max(days_max * 86_400, days_min * 86_400))
        return self.anchor - timedelta(seconds=seconds)

    def recent(self, *, days: int = 90, bias: float = 2.4) -> datetime:
        """A moment in the past, weighted towards *now*.

        Real systems have far more activity this week than in the same week
        last year, and a uniform spread makes every "recent activity" panel
        look empty.
        """
        fraction = self._random.random() ** bias
        return self.anchor - timedelta(seconds=fraction * days * 86_400)

    def ahead(self, *, days_min: int = 1, days_max: int = 120) -> datetime:
        seconds = self._random.randint(days_min * 86_400, days_max * 86_400)
        return self.anchor + timedelta(seconds=seconds)

    def between(self, start: datetime, end: datetime) -> datetime:
        if end <= start:
            return start
        span = int((end - start).total_seconds())
        return start + timedelta(seconds=self._random.randint(0, span))

    def business_hour(self, moment: datetime) -> datetime:
        """Move a timestamp into a plausible working hour.

        Charts bucketed by hour are unreadable when events are spread evenly
        across the night.
        """
        return moment.replace(
            hour=self._random.randint(8, 18),
            minute=self._random.randint(0, 59),
            second=self._random.randint(0, 59),
            microsecond=0,
        )

    def past_business_hour(self, moment: datetime) -> datetime:
        """`business_hour` for something that has already *happened*.

        Moving a moment from this morning to a random working hour can move it
        past the anchor — an audit entry or a sign-in dated an hour after the
        seed ran, which the activity feed then shows as "in 1 hour". Such a
        moment goes back a day instead: still recent, never in the future.
        """
        placed = self.business_hour(moment)
        while placed > self.anchor:
            placed -= timedelta(days=1)
        return placed
