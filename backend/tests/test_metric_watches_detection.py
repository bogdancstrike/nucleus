"""Anomaly alerts (§22): watch a metric and notify on a spike or a drop: metric watches detection."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

import pytest

from src.services.analytics import metric_watches as service
from tests.metric_watches_support import (  # noqa: F401
    CONFIG,
    spike,
)


def test_a_spike_against_a_steady_window_is_unusual():
    values = [10, 11, 9, 10, 12, 10, 9, 40]
    verdict = service.judge(values, 7, CONFIG)
    assert verdict["unusual"] is True
    assert verdict["direction"] == "up"
    assert verdict["severity"] == "CRITICAL"
    assert verdict["expected"] == pytest.approx(10.14, abs=0.01)
    assert verdict["upper"] > verdict["expected"] > verdict["lower"]


def test_an_ordinary_point_is_not():
    values = [10, 11, 9, 10, 12, 10, 9, 11]
    assert service.judge(values, 7, CONFIG)["unusual"] is False


def test_too_little_history_is_no_verdict():
    assert service.judge([1, 2, 30], 2, CONFIG) is None


def test_a_drop_respects_direction_and_the_partial_bucket():
    values = [50, 52, 49, 51, 50, 48, 50, 5]
    assert service.judge(values, 7, CONFIG)["unusual"] is True
    assert service.judge(values, 7, CONFIG, partial=True)["unusual"] is False
    assert service.judge(values, 7, {**CONFIG, "direction": "up"})["unusual"] is False
    assert service.judge(values, 7, {**CONFIG, "direction": "down"})["direction"] == "down"


def test_a_flat_zero_baseline_does_not_make_one_row_infinite():
    values = [0, 0, 0, 0, 0, 0, 0, 1]
    verdict = service.judge(values, 7, CONFIG)
    assert verdict["stddev"] == 1.0
    assert verdict["unusual"] is False
    assert service.judge([0] * 7 + [5], 7, CONFIG)["unusual"] is True
    averaged = service.judge([0.0] * 7 + [0.5], 7, {**CONFIG, "measure": "avg"})
    assert averaged["stddev"] < 0.001
    assert averaged["lower"] < 0 or averaged["lower"] == pytest.approx(0, abs=1e-3)


def test_sensitivity_and_an_explicit_threshold():
    assert service.threshold_of({"sensitivity": "high"}) == 2.2
    assert service.threshold_of({"sensitivity": "low"}) == 4.0
    assert service.threshold_of({"sensitivity": "zany"}) == 3.0
    assert service.threshold_of({"sensitivity": "low", "threshold": 1.5}) == 1.5


def test_seasonal_reads_the_same_slot_in_earlier_cycles():
    week = [5, 5, 5, 5, 5, 40, 40]
    values = week * 5
    seasonal = {**CONFIG, "method": "seasonal", "granularity": "day"}
    # A Saturday at the usual Saturday level is not a spike seasonally …
    assert service.judge(values, 33, seasonal)["unusual"] is False
    assert service.baseline(values, 33, seasonal) == [40, 40, 40, 40]
    # … though against the rolling window it would be.
    assert service.judge(values, 33, {**CONFIG, "window": 5})["unusual"] is True


def test_annotate_adds_the_band_to_every_judged_point():
    points = [{"at": f"2026-01-{i + 1:02d}T00:00:00+00:00", "value": v} for i, v in enumerate([3, 3, 3, 3, 30])]
    out = service.annotate(points, {**CONFIG, "window": 3})
    assert "expected" not in out[0]
    assert out[-1]["unusual"] is True


def test_floor_aligns_buckets():
    moment = datetime(2026, 11, 12, 15, 42, tzinfo=timezone.utc)  # a Thursday
    assert service._floor(moment, "hour").hour == 15
    assert service._floor(moment, "day").hour == 0
    assert service._floor(moment, "week").weekday() == 0


def test_numbers_read_well():
    assert service._number(1234.0) == "1,234"
    assert service._number(2.5) == "2.50"


@pytest.mark.parametrize("payload,field", [
    ({"name": ""}, "name"),
    ({"name": "x", "dataset": "ticket", "measure": "median"}, "measure"),
    ({"name": "x", "dataset": "ticket", "granularity": "minute"}, "granularity"),
    ({"name": "x", "dataset": "ticket", "filters": []}, "filters"),
    ({"name": "x", "dataset": "ticket", "threshold": "high"}, "threshold"),
    ({"name": "x", "dataset": "ticket", "threshold": 20}, "threshold"),
    ({"name": "x", "dataset": "ticket", "window": "a"}, "window"),
    ({"name": "x", "dataset": "ticket", "window": 1}, "window"),
    ({"name": "x", "dataset": "ticket", "channels": ["pigeon"]}, "channels"),
    ({"name": "x", "dataset": "ticket", "recipient_ids": "me"}, "recipient_ids"),
])
def test_validation_names_the_field(payload, field):
    from src.core.http.errors import ValidationError

    with pytest.raises(ValidationError) as caught:
        service.validated(payload)
    assert caught.value.details.get("field") == field


def test_validation_fills_the_defaults():
    values = service.validated({"name": "Tickets", "dataset": "ticket", "threshold": "", "enabled": False,
                                "recipient_ids": [str(uuid4())], "description": " "})
    assert values["measure"] == "count" and values["granularity"] == "day"
    assert values["channels"] == ["in_app"]
    assert values["threshold"] is None
    assert values["enabled"] is False
    assert values["description"] is None
    assert service.validated({"window": 30}, partial=True) == {"window": 30}
    from src.core.http.errors import ValidationError

    with pytest.raises(ValidationError):
        service.validated([])
    for loose in (0, "false"):  # a switch is a JSON boolean; "false" used to read as on
        with pytest.raises(ValidationError, match="enabled must be true or false"):
            service.validated({"enabled": loose}, partial=True)
