"""Kept only as an import path: `test_assistant_sources` imports its helpers from here.

The knowledge tests now live in `test_knowledge_*.py` with their shared helpers
in `knowledge_support`; this module goes once that import points there.
"""

from __future__ import annotations

from tests.knowledge_support import _file, stub_converter  # noqa: F401
