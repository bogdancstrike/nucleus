"""`maps/endpoint.json` is the API surface, so this is where it gets checked: endpoint map rejected."""

from __future__ import annotations

import pytest

from src.api import endpoint_map
from src.api import endpoint_routes
from tests.endpoint_map_support import PUBLIC, _base, _write  # noqa: F401


def test_the_public_endpoints_answer_without_a_token(client):
    """The other half: the four that must stay reachable, still are.

    Without this the sweep above could be satisfied by making everything
    private, including the metadata the sign-in page cannot start without.

    "Not 401" rather than "200": `/health/status` reports **503** when a
    dependency is down, which is the whole point of it — and this suite runs
    with every dependency pointed at a closed port unless a database is
    configured. What is asserted is *reachability*, not health.
    """
    for url in PUBLIC:
        assert client.get(url).status_code != 401, url


def test_the_public_list_names_only_endpoints_that_exist():
    # A stale entry would be a hole nobody notices: it exempts a URL that has
    # moved, and the endpoint at its new address is swept as it should be —
    # until the day the old name comes back.
    mounted = {route["url"] for route in endpoint_routes.routes()}
    assert set(PUBLIC) <= mounted


def test_missing_map_is_a_clear_failure(tmp_path):
    with pytest.raises(FileNotFoundError, match="endpoint map not found"):
        endpoint_routes.load(tmp_path / "absent.json")


def test_unknown_handler_is_rejected(tmp_path):
    bad = _base(exec_method={"module_name": "src.api.platform.health", "method_name": "nope"})
    with pytest.raises(ImportError, match="no callable"):
        endpoint_map.verify(_write(tmp_path, bad))


def test_unknown_module_is_rejected(tmp_path):
    bad = _base(exec_method={"module_name": "src.api.nowhere", "method_name": "x"})
    with pytest.raises(ModuleNotFoundError):
        endpoint_map.verify(_write(tmp_path, bad))


def test_duplicate_operation_is_rejected(tmp_path):
    document = _base()
    document["endpoints"].append(dict(document["endpoints"][0], api_url="/other"))
    with pytest.raises(ValueError, match="duplicate operation_name"):
        endpoint_map.verify(_write(tmp_path, document))


def test_path_repeating_its_namespace_is_rejected(tmp_path):
    """QF strips a leading `/{namespace}`, so `/platform/x` would mount at `/x`."""
    bad = _base(api_url="/platform/health")
    with pytest.raises(ValueError, match="must not repeat its namespace"):
        endpoint_map.verify(_write(tmp_path, bad))


def test_undeclared_namespace_is_rejected(tmp_path):
    bad = _base(namespace="nowhere")
    with pytest.raises(ValueError, match="not declared"):
        endpoint_map.verify(_write(tmp_path, bad))


def test_undeclared_model_is_rejected(tmp_path):
    bad = _base(model_name="Nope")
    with pytest.raises(ValueError, match="model_name"):
        endpoint_map.verify(_write(tmp_path, bad))


def test_relative_api_url_is_rejected(tmp_path):
    bad = _base(api_url="health/live")
    with pytest.raises(ValueError, match="must start with"):
        endpoint_map.verify(_write(tmp_path, bad))


def test_prefix_mismatch_is_rejected(tmp_path):
    document = _base()
    document["namespaces"] = [{"name": "elsewhere", "description": "x"}]
    document["endpoints"][0]["namespace"] = "elsewhere"
    with pytest.raises(ValueError, match="API_PREFIX"):
        endpoint_map.check_prefix("/platform", _write(tmp_path, document))


@pytest.mark.parametrize(("document", "says"), [
    ({"namespaces": [], "models": {}}, "missing required key 'endpoints'"),
])
def test_a_map_missing_a_section_is_refused(tmp_path, document, says):
    with pytest.raises(ValueError, match=says):
        endpoint_routes.load(_write(tmp_path, document))


@pytest.mark.parametrize(("overrides", "says"), [
    ({"operation_name": ""}, "needs an operation_name"),
    ({"request_method": []}, "at least one verb"),
    ({"exec_method": {"module_name": "src.api.platform.health"}}, "module_name and method_name"),
])
def test_an_incomplete_endpoint_is_refused(tmp_path, overrides, says):
    with pytest.raises(ValueError, match=says):
        endpoint_map.verify(_write(tmp_path, _base(**overrides)))


def test_the_command_line_checks_the_map_and_prints_the_surface(capsys):
    assert endpoint_map.main([]) == 0
    out = capsys.readouterr().out
    assert "map is valid" in out and "/health/live" in out
