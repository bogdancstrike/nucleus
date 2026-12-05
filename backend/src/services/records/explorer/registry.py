"""Every explorable dataset, declared once."""

from __future__ import annotations

import functools
from typing import Any

from src.core.http.errors import ValidationError
from src.services.records.explorer.datasets import (
    customer,
    device,
    order,
    project,
    task,
    ticket,
)
from src.services.records.explorer.model import Resource
from src.services.records.explorer.references import bind_registry


@functools.lru_cache(maxsize=1)
def _resources() -> dict[str, Resource]:
    """Built on first use so importing the explorer does not pull every model at boot.

    And built *once*: the declarations are immutable, and rebuilding all six
    on every call was most of `/api/relationships/network`'s time (it asks
    hundreds of times per request).
    """
    import src.models.records_analytics  # noqa: F401  (Customer.health_score / health_band)

    return {key: module.declare() for key, module in (
        ("task", task),
        ("ticket", ticket),
        ("project", project),
        ("customer", customer),
        ("order", order),
        ("device", device),
    )}



def resources() -> dict[str, Resource]:
    """Public registry accessor; returned declarations are immutable (the dict is a copy)."""
    return dict(_resources())


def resource_for(key: Any, *, principal=None) -> Resource:
    resource = resources().get(str(key or ""))
    if resource is None:
        raise ValidationError(
            "Unknown explorer resource.",
            details={"resource_type": str(key or ""), "available": sorted(resources())},
        )
    if principal is not None:
        principal.require(resource.permission)
    return resource


# A declaration names the dataset a foreign key points at through the registry.
bind_registry(resources)
