"""Patching a name in a service that is split into a package of submodules.

A package facade (`core.utils.facade.lazy`) resolves names on first use, and each
submodule binds the names it imports — so patching the facade alone changes
nothing the code reads. `patch_package` patches every submodule that binds the
name; the facade reads through to them (it caches nothing).
"""

from __future__ import annotations

import importlib
import pkgutil
from types import ModuleType
from typing import Any


def patch_package(monkeypatch, package: ModuleType, name: str, value: Any) -> None:
    # Import every submodule before patching any: a module imported mid-way
    # would bind the patched value and keep it as its "original".
    modules = [importlib.import_module(info.name)
               for info in pkgutil.walk_packages(package.__path__, package.__name__ + ".")]
    # A test that patched `package.name` directly leaves, once monkeypatch
    # undoes it, a concrete attribute on the facade package: it shadows the
    # lazy lookup, and every later patch of the submodules would be invisible
    # to code calling `package.name()`. A lazily exported name is never meant
    # to be concrete, so the leftover goes.
    is_facade = callable(vars(package).get("__getattr__"))
    if is_facade and name in vars(package) and name in getattr(package, "__all__", ()):
        delattr(package, name)
    hits = 0
    for module in modules:
        if name in vars(module):
            monkeypatch.setattr(module, name, value)
            hits += 1
    assert hits, f"{package.__name__} binds no {name!r}"
