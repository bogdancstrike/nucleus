"""The RRULE-like series rule: weekday sets and the next date of a repeating pattern."""

from __future__ import annotations

import calendar as calendar_module
from datetime import datetime, timedelta
from typing import Any


#: RRULE weekday codes, in the order `date.weekday()` numbers them.
WEEKDAYS: tuple[str, ...] = ("MO", "TU", "WE", "TH", "FR", "SA", "SU")


_WEEKDAY_INDEX = {code: index for index, code in enumerate(WEEKDAYS)}


def _weekdays(raw: Any) -> tuple[int, ...]:
    """`["MO","WE"]` → the weekday numbers `date.weekday()` uses."""
    if not isinstance(raw, (list, tuple)):
        return ()
    return tuple(
        sorted(
            {
                _WEEKDAY_INDEX[str(code).upper()]
                for code in raw
                if str(code).upper() in _WEEKDAY_INDEX
            }
        )
    )


def _series(
    first: datetime, frequency: str, interval: int, days: tuple[int, ...], stop: datetime
):
    """The start times of a series, in order, up to `stop`.

    A generator, because the caller stops as soon as the window is behind it —
    a weekly series that began in 2019 must not build six years of datetimes to
    answer a question about next week.

    `WEEKLY` with `byday` steps week by week and yields the named days inside
    each; `MONTHLY` keeps the day of the month and skips months too short for
    it, which is the reading that never silently moves the 31st to the 1st.
    """
    if frequency == "DAILY":
        step = timedelta(days=interval)
        moment = first
        while moment < stop:
            yield moment
            moment += step
        return

    if frequency == "WEEKLY":
        wanted = days or (first.weekday(),)
        # The Monday of the first occurrence's week, so the named days can be
        # walked in order within each step.
        week = (first - timedelta(days=first.weekday())).replace(
            hour=first.hour, minute=first.minute, second=first.second, microsecond=0
        )
        while week < stop:
            for weekday in wanted:
                moment = week + timedelta(days=weekday)
                if moment >= first:
                    yield moment
            week += timedelta(weeks=interval)
        return

    # MONTHLY, on the same day of the month.
    year, month, day = first.year, first.month, first.day
    while True:
        length = calendar_module.monthrange(year, month)[1]
        if day <= length:
            moment = first.replace(year=year, month=month, day=day)
            if moment >= stop:
                return
            if moment >= first:
                yield moment
        month += interval
        while month > 12:
            month -= 12
            year += 1
        if year > stop.year + 1:
            return
