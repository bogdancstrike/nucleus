"""Feature flags, enforced end to end (§27): feature flags cache catalogue."""

from __future__ import annotations

import re

from src.core.runtime import features
from src.core.runtime.feature_catalogue import FEATURES, FEATURES_BY_KEY, RETIRED
from src.services.platform import settings as service
from tests.feature_flags_support import (  # noqa: F401
    _frontend_features,
    flags,
)


def test_controls_lists_what_a_flag_takes_away():
    controls = service._controls("time-tracking")
    assert "/time" in controls["routes"]
    assert any(row["url"] == "/api/time/timer" for row in controls["endpoints"])
    assert service._controls("workflows")["dependents"] == ["workflow-canvas", "webhooks"]
    assert service._controls("installation-own")["endpoints"] == []


def test_the_catalogue_is_internally_consistent():
    assert "mobile-layout" in RETIRED
    assert all(feature.key not in RETIRED for feature in FEATURES)
    owners = features.endpoint_owners()
    assert owners["/api/time/timer"] == "time-tracking"
    assert owners["/admin/flags"] is None


def test_every_frontend_feature_key_is_in_the_catalogue():
    source = _frontend_features()
    block = source[source.index("export const FEATURES = {"):source.index("} as const;")]
    keys = set(re.findall(r':\s*"([a-z0-9-]+)"', block))
    assert keys, "no keys parsed from features.ts"
    assert keys == set(FEATURES_BY_KEY), sorted(keys ^ set(FEATURES_BY_KEY))


def test_the_frontend_route_map_matches_the_catalogue():
    source = _frontend_features()
    block = source[source.index("export const ROUTE_FLAGS"):]
    block = block[:block.index("};")]
    frontend = dict(re.findall(r'"(/[^"]*)":\s*"([a-z0-9-]+)"', block))
    catalogue = {route: feature.key for feature in FEATURES for route in feature.routes}
    assert frontend == catalogue
