"""Feature flags, enforced end to end (§27): feature flags map endpoint."""

from __future__ import annotations

import uuid
from types import SimpleNamespace

import pytest

from tests.feature_flags_support import ENTRIES, FLAGGED, PREFIX, _signed_in, _url, flags  # noqa: F401
from tests.patching import patch_package
from src.core.runtime import features
from src.core.runtime.feature_catalogue import CORE_ENDPOINTS, FEATURES, FEATURES_BY_KEY


@pytest.mark.parametrize("entry", ENTRIES, ids=lambda e: e["operation_name"])
def test_every_endpoint_has_a_flag_decision(entry):
    """Owned by a flag or declared core — never undecided."""
    key, decided = features.owner_of(entry["api_url"])
    assert decided, (
        f"{entry['api_url']} belongs to no feature flag and is not in CORE_ENDPOINTS — "
        "add it to a Feature.endpoints in core/runtime/feature_catalogue.py, or to CORE_ENDPOINTS"
    )
    assert key is None or key in FEATURES_BY_KEY


def test_the_flag_management_endpoints_are_never_flagged():
    for entry in ENTRIES:
        if entry["api_url"].startswith("/admin/flags") or entry["api_url"] in ("/api/me",):
            assert features.owner_of(entry["api_url"])[0] is None, entry["api_url"]


def test_every_endpoint_pattern_in_the_catalogue_claims_something():
    """A pattern that matches nothing is a typo that gates nothing."""
    urls = [entry["api_url"] for entry in ENTRIES]
    for feature in FEATURES:
        for pattern in feature.endpoints:
            assert any(features._score(pattern, url) is not None for url in urls), (feature.key, pattern)
    for pattern in CORE_ENDPOINTS:
        assert any(features._score(pattern, url) is not None for url in urls), pattern


@pytest.mark.parametrize("entry", FLAGGED, ids=lambda e: e["operation_name"])
def test_a_flagged_endpoint_refuses_when_off_and_works_when_on(entry, client, flags, monkeypatch):
    key = features.owner_of(entry["api_url"])[0]
    module = __import__(entry["exec_method"]["module_name"], fromlist=["_"])
    calls: list[str] = []

    def stub(*_args, **_kwargs):
        calls.append("called")
        return {"stub": True}, 200

    monkeypatch.setattr(module, entry["exec_method"]["method_name"], stub)
    if not entry["api_url"].startswith("/public/"):
        # A signed-in caller: anonymous calls to these get the handler's 401.
        patch_package(monkeypatch, features, "_caller", lambda: SimpleNamespace(
            user_id=uuid.uuid4(), role_code="ADMINISTRATOR", groups=(), organization_id=None,
        ))
    method = entry["request_method"][0].lower()
    url = _url(entry["api_url"])

    flags.off(key)
    refused = getattr(client, method)(url, json={})
    assert refused.status_code == 404, (key, url, refused.get_json())
    assert refused.get_json() == {
        "error": "feature_disabled", "feature": key, "message": f"{FEATURES_BY_KEY[key].name} is switched off.",
    }
    assert calls == []

    flags.off()
    allowed = getattr(client, method)(url, json={})
    assert allowed.status_code == 200, (key, url, allowed.get_json())
    assert allowed.get_json() == {"stub": True}


def test_a_child_endpoint_refuses_when_only_its_parent_is_off(client, flags, monkeypatch):
    import src.api.automation.workflow_graph as module

    monkeypatch.setattr(module, "graph", lambda *a, **k: ({"stub": True}, 200))
    _signed_in(monkeypatch)
    flags.off("workflows")
    answer = client.get(f"{PREFIX}/api/automations/rules/{uuid.uuid4()}/graph")
    assert answer.status_code == 404
    assert answer.get_json()["feature"] == "workflow-canvas"


def test_an_anonymous_call_to_a_switched_off_endpoint_gets_the_401_first(client, flags):
    flags.off("maps")
    assert client.get(f"{PREFIX}/api/maps/catalog").status_code == 401


def test_ai_master_switch_takes_every_ai_endpoint_with_it(client, flags, monkeypatch):
    import src.api.ai.assistant as module

    _signed_in(monkeypatch)
    monkeypatch.setattr(module, "brief", lambda *a, **k: ({"stub": True}, 200))
    flags.off("ai")
    assert client.get(f"{PREFIX}/api/assistant/brief").get_json()["error"] == "feature_disabled"


def test_core_endpoints_are_untouched_by_every_flag_being_off(client, flags, monkeypatch):
    import src.api.platform.health as module

    monkeypatch.setattr(module, "liveness", lambda *a, **k: ({"stub": True}, 200))
    flags.off(*FEATURES_BY_KEY)
    assert client.get(f"{PREFIX}/health/live").status_code == 200


def test_impersonation_header_is_refused_while_impersonation_is_off(client, flags):
    flags.off("impersonation")
    answer = client.get(f"{PREFIX}/health/live", headers={"X-Impersonate-User": str(uuid.uuid4())})
    assert answer.status_code == 404
    assert answer.get_json()["feature"] == "impersonation"


def test_a_preflight_is_never_gated(client, flags):
    flags.off("maps")
    assert client.options(f"{PREFIX}/api/maps/catalog").status_code != 404
