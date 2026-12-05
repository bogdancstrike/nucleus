"""Feature flags, enforced end to end (§27): feature flags map evaluate."""

from __future__ import annotations

import uuid
from types import SimpleNamespace

import pytest

from tests.feature_flags_support import PREFIX, _all_on, _state, flags  # noqa: F401
from tests.patching import patch_package
from src.core.runtime import features
from src.core.runtime.feature_catalogue import FEATURES
from src.core.runtime.features import FeatureDisabledError
from src.services.platform import settings as service
from tests.feature_flags_map_support import FLAGGED_ENTRIES  # noqa: F401


def test_the_gate_evaluates_the_signed_in_caller(client, flags, monkeypatch):
    """Targeted at a role: on for an administrator, off for a viewer."""
    import src.api.records.maps as module

    monkeypatch.setattr(module, "catalogue", lambda *a, **k: ({"stub": True}, 200))
    flags.set(_all_on(maps=_state("maps", rollout_percentage=0, target_roles=("ADMINISTRATOR",))))
    admin = SimpleNamespace(user_id=uuid.uuid4(), role_code="ADMINISTRATOR", groups=(), organization_id=None)
    viewer = SimpleNamespace(user_id=uuid.uuid4(), role_code="VIEWER", groups=(), organization_id=None)

    patch_package(monkeypatch, features, "_caller", lambda: admin)
    assert client.get(f"{PREFIX}/api/maps/catalog").status_code == 200
    patch_package(monkeypatch, features, "_caller", lambda: viewer)
    assert client.get(f"{PREFIX}/api/maps/catalog").get_json()["error"] == "feature_disabled"


def test_a_bad_token_reads_as_anonymous_to_the_gate(monkeypatch):
    def boom(**_):
        raise RuntimeError("bad token")

    monkeypatch.setattr("src.core.auth.caller.principal_from_request", boom)
    assert features._caller() is None


def test_evaluate_off_means_off_for_everybody():
    assert features.evaluate(enabled=False, key="k", rollout=100, user_ids=["u"], user_id="u") is False


@pytest.mark.parametrize(
    ("targets", "reader"),
    [
        ({"user_ids": ["7"]}, {"user_id": "7"}),
        ({"roles": ["MANAGER"]}, {"role_code": "MANAGER"}),
        ({"group_ids": ["ops"]}, {"groups": ("ops",)}),
        ({"organization_ids": ["org-1"]}, {"organization_id": "org-1"}),
    ],
)
def test_evaluate_a_target_always_has_it(targets, reader):
    assert features.evaluate(enabled=True, key="k", rollout=0, **targets, **reader) is True
    assert features.evaluate(enabled=True, key="k", rollout=0, **targets) is False


def test_evaluate_percentage_is_stable_and_proportional():
    users = [uuid.UUID(int=i) for i in range(400)]
    first = [features.evaluate(enabled=True, key="k", rollout=25, user_id=u) for u in users]
    again = [features.evaluate(enabled=True, key="k", rollout=25, user_id=u) for u in users]
    assert first == again
    assert 60 < sum(first) < 140
    assert features.evaluate(enabled=True, key="k", rollout=25, user_id=None) is False
    assert features.evaluate(enabled=True, key="k", rollout=100) is True


def test_is_on_reads_a_row_with_organization_targeting():
    row = SimpleNamespace(
        enabled=True, key="k", rollout_percentage=0, target_user_ids=None, target_roles=None,
        target_group_ids=None, target_organization_ids=["o"],
    )
    assert service.is_on(row, user_id=None, role_code=None, organization_id="o") is True
    assert service.is_on(row, user_id=None, role_code=None) is False


def test_enabled_map_applies_parents_and_unknown_keys(flags):
    flags.set(_all_on(ai=_state("ai", enabled=False), custom=_state("custom", enabled=False)))
    reader = SimpleNamespace(user_id=uuid.uuid4(), role_code="ADMINISTRATOR", groups=(), organization_id=None)
    answer = features.enabled_map(reader)
    assert answer["ai"] is False and answer["ai-assistant"] is False
    assert answer["custom"] is False
    assert answer["maps"] is True
    assert features.is_enabled("no-such-flag", reader) is True
    assert features.globally_enabled("ai-documents") is False


def test_enabled_map_looks_up_groups_only_when_a_flag_targets_one(flags, monkeypatch):
    looked: list[object] = []
    patch_package(monkeypatch, features, "_group_ids", lambda uid: looked.append(uid) or ("g-1",))
    reader = SimpleNamespace(user_id="u", role_code="VIEWER", groups=(), organization_id=None)
    features.enabled_map(reader)
    assert looked == []
    flags.set(_all_on(maps=_state("maps", rollout_percentage=0, target_group_ids=("g-1",))))
    assert features.enabled_map(reader)["maps"] is True
    assert looked == ["u"]


def test_require_raises_the_documented_error(flags):
    flags.off("maps")
    with pytest.raises(FeatureDisabledError) as caught:
        features.require("maps")
    assert caught.value.status_code == 404
    assert caught.value.to_dict()["feature"] == "maps"
    features.require("calendar")


def test_state_on_with_no_row_gates_nothing():
    assert features.state_on(None) is True


def test_listing_every_flags_endpoints_is_cheap():
    """`/admin/flags` asks for every flag's endpoints; it used to cost ~200 ms."""
    import time

    from src.core.runtime.feature_catalogue import FEATURES

    features.endpoints_of(FEATURES[0].key)  # warm
    started = time.perf_counter()
    rows = [features.endpoints_of(feature.key) for feature in FEATURES]
    assert time.perf_counter() - started < 0.05
    assert sum(len(found) for found in rows) == len(FLAGGED_ENTRIES())
