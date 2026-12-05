"""Reading the endpoint map: the file, its namespaces and the routes it declares."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any


#: `backend/` — QF resolves `endpoint_json_path` against this.
BACKEND_ROOT = Path(__file__).resolve().parents[2]


#: Relative, because that is what `FrameworkSettings.endpoint_json_path` wants.
ENDPOINT_MAP_RELATIVE = "maps/endpoint.json"


ENDPOINT_MAP = BACKEND_ROOT / ENDPOINT_MAP_RELATIVE


@lru_cache(maxsize=4)
def load(path: str | Path | None = None) -> dict[str, Any]:
    target = Path(path) if path else ENDPOINT_MAP
    if not target.exists():
        raise FileNotFoundError(
            f"endpoint map not found at {target}. The API surface is declared "
            "there; the process cannot serve anything without it."
        )
    document = json.loads(target.read_text(encoding="utf-8"))
    for key in ("namespaces", "models", "endpoints"):
        if key not in document:
            raise ValueError(f"{target}: missing required key {key!r}")
    return document


def namespaces(path: str | Path | None = None) -> list[dict[str, str]]:
    return list(load(path)["namespaces"])


def routes(path: str | Path | None = None) -> list[dict[str, Any]]:
    """The endpoints, normalised into the shape `/meta/routes` publishes.

    `url` is the full mounted path: QF prefixes a namespace's endpoints with
    `/{namespace}`, so that is reproduced here rather than guessed at.
    """
    document = load(path)
    out = []
    for entry in document["endpoints"]:
        namespace = entry["namespace"]
        exec_method = entry["exec_method"]
        out.append(
            {
                "operation": entry["operation_name"],
                "namespace": namespace,
                "url": f"/{namespace}{entry['api_url']}",
                "methods": [m.upper() for m in entry["request_method"]],
                "description": entry.get("description", ""),
                "handler": f"{exec_method['module_name']}:{exec_method['method_name']}",
            }
        )
    return out
