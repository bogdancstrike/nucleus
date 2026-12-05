"""Shared fixtures and helpers for the layering tests."""

from __future__ import annotations

import pathlib
import re


SRC = pathlib.Path(__file__).resolve().parents[1] / "src"


#: Which packages each layer may import from ours. `config` is settings and is
#: readable everywhere; `seed` is a tool that sits outside the layering and may
#: read all of it.
ALLOWED: dict[str, set[str]] = {
    "models": {"models", "config"},
    "core": {"core", "models", "config"},
    "services": {"services", "core", "models", "config"},
    "api": {"api", "services", "core", "models", "config"},
    "seed": {"seed", "services", "core", "models", "config"},
}


#: What a layer may not name at all, whatever the module.
FORBIDDEN_MODULES: dict[str, tuple[str, ...]] = {
    # A service that reads `flask.request` cannot be called by the seed, the
    # importer or another service — and those are its three other callers.
    "services": ("flask",),
    "models": ("flask", "sqlalchemy.orm.session"),
}


#: Querying belongs to the layer that owns the question.
SQL_IN_HANDLERS = re.compile(r"\b(?:select\(|session\.execute\(|session\.query\()")


def modules(layer: str) -> list[pathlib.Path]:
    """Every module of a layer, subpackages included (`__init__` files too: a
    package facade imports like any other module)."""
    return sorted((SRC / layer).rglob("*.py"))


def imported(path: pathlib.Path) -> set[str]:
    """The `src.<package>` names a module imports, wherever the import sits."""
    text = path.read_text()
    return {
        match.group(1)
        for match in re.finditer(r"(?:from|import)\s+src\.([a-z_]+)", text)
    }


LAYERS = sorted(ALLOWED)


def _modules_serving_only_public_endpoints() -> set[str]:
    """Handler modules every one of whose endpoints is deliberately public.

    Derived from `test_endpoint_map.PUBLIC` — the one declaration of what may
    answer without a credential, each entry with its reason — rather than by
    naming `health.py` here. A second list of exemptions is how an endpoint
    ends up exempt in one test and asserted in the other.
    """
    import json

    from tests.endpoint_map_support import PUBLIC

    payload = json.loads((SRC.parent / "maps/endpoint.json").read_text())
    namespace = payload["namespace_name"] if "namespace_name" in payload else "platform"
    by_module: dict[str, list[bool]] = {}
    for entry in payload["endpoints"]:
        module = str(entry["exec_method"]["module_name"])
        if not module.startswith("src.api."):
            continue
        address = f"/{entry['namespace']}{entry['api_url']}" if entry.get("namespace") else (
            f"/{namespace}{entry['api_url']}"
        )
        by_module.setdefault(module.rsplit(".", 1)[1], []).append(address in PUBLIC)
    return {name for name, flags in by_module.items() if all(flags)}
