"""The layering rule, asserted rather than described (§architecture) — layering."""

from __future__ import annotations

import pytest

from tests.layering_support import (  # noqa: F401
    ALLOWED,
    FORBIDDEN_MODULES,
    LAYERS,
    SQL_IN_HANDLERS,
    SRC,
    _modules_serving_only_public_endpoints,
    imported,
    modules,
)


@pytest.mark.parametrize("layer", LAYERS)
def test_a_layer_imports_only_what_it_is_allowed_to(layer: str):
    found = modules(layer)
    # Guard against the test passing by looking at nothing, which is how a
    # glob-based rule goes quiet after a directory is renamed.
    assert len(found) > 3, f"no modules found for {layer}"

    for path in found:
        for package in imported(path):
            assert package in ALLOWED[layer], (
                f"{path.relative_to(SRC)} imports src.{package}, "
                f"which {layer} may not depend on"
            )


@pytest.mark.parametrize("layer", sorted(FORBIDDEN_MODULES))
def test_a_layer_does_not_reach_for_what_it_must_not_know(layer: str):
    for path in modules(layer):
        text = path.read_text()
        for forbidden in FORBIDDEN_MODULES[layer]:
            assert f"import {forbidden}" not in text, (
                f"{path.relative_to(SRC)} imports {forbidden}"
            )


def test_a_handler_names_a_permission_and_calls_a_service():
    """Every endpoint module is thin, and gated.

    Two properties, both of which have failed elsewhere in this file's absence:
    a handler that queries directly is a rule outside its service, and a
    handler with no `@requires` is an endpoint whose only protection is that
    nobody found it (`test_endpoint_map.py` is the other half of that).
    """
    public = _modules_serving_only_public_endpoints()
    # Nothing is *entirely* public any more, and the module that used to be is
    # the interesting case: `health` serves three unauthenticated probes — what
    # an orchestrator and an uptime monitor poll, neither of which holds a
    # token — and one gated endpoint, the *history*, because a record of when
    # the platform was broken is operational detail rather than a liveness
    # signal (§24). So it falls through to the check below and has to pass it.
    #
    # `signed_blobs` is the one module that is public on purpose: it serves
    # local-store bytes to whoever holds a signed link, and the signature is
    # the credential (its docstring and `test_endpoint_map.PUBLIC` say why).
    #
    # Asserted as a set rather than ignored, so a module that becomes entirely
    # public by accident shows up here rather than being waved past.
    assert public == {"signed_blobs"}, public

    for path in modules("api"):
        text = path.read_text()
        # `handler.py` is the adapter, `endpoint_routes.py` reads the map,
        # `endpoint_map.py` validates it and `__init__.py` is empty; none is a
        # handler module.
        if path.name in {"endpoint_map.py", "endpoint_routes.py", "handler.py", "__init__.py"}:
            continue
        if path.stem in public:
            continue
        # The socket is not a QF-mounted resource and cannot carry a decorator
        # that reads `flask.request` in the same way: it verifies the token
        # itself and closes on failure, which `test_websocket.py` asserts.
        if path.name == "websocket.py":
            assert "verify_token" in text, "the socket no longer verifies its token"
            continue
        assert not SQL_IN_HANDLERS.search(text), f"src/api/{path.name} queries the database"
        assert "@requires" in text or "@authenticated" in text or "@optional" in text, (
            f"src/api/{path.name} has no gated handler"
        )


def test_the_layers_are_the_layers_the_document_describes():
    """The document names four layers plus the seed; this is where that stops
    being true if a fifth is added without deciding what it may import."""
    assert sorted(ALLOWED) == ["api", "core", "models", "seed", "services"]
    for layer in ALLOWED:
        assert (SRC / layer).is_dir(), f"src/{layer} is in the rule and not on disk"
