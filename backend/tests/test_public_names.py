"""Every name a package exports is real.

A package's `__all__` — written out, or built by a lazy facade
(`src.core.utils.facade.lazy`) — is its public surface. A split that moves a
function and forgets the facade leaves a name that fails only when first
used; a stray entry (`"annotations"`, from `from __future__ import
annotations`) promises something that is not an API. Both fail here.
"""

from __future__ import annotations

import importlib
import pathlib

import pytest

SRC = pathlib.Path(__file__).resolve().parents[1] / "src"
PACKAGES = sorted(
    ".".join(init.parent.relative_to(SRC.parent).parts)
    for init in SRC.rglob("__init__.py")
    if "__all__" in init.read_text()
)


@pytest.mark.parametrize("package", PACKAGES)
def test_every_exported_name_resolves(package):
    module = importlib.import_module(package)
    exported = list(module.__all__)
    assert "annotations" not in exported, f"{package}.__all__ lists the __future__ import"
    missing = [name for name in exported if not hasattr(module, name)]
    assert not missing, f"{package}.__all__ names what it does not have: {missing}"
