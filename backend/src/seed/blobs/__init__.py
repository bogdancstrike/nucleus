"""Real bytes for the seeded files (§20)."""

from __future__ import annotations

from src.core.utils.facade import lazy

__getattr__, __dir__, __all__ = lazy(__name__, {
    "bodies": ("_pdf", "_pdf_escape", "body_for"),
    "images": ("_INK", "_PAPER", "_AXIS", "_png"),
    "writing": ("_legacy_pixel", "materialise"),
})
