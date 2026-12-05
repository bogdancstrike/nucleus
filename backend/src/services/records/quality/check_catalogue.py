"""Every data-quality check, declared."""

from __future__ import annotations

from src.services.records.quality.checks import Check
from src.services.records.quality.contradiction_checks import contradictions
from src.services.records.quality.gap_checks import facts, gaps


def catalogue() -> list[Check]:
    """Every check, in the order a reader meets them.

    A function rather than a constant because two of the checks are relative to
    now, and a module-level tuple would freeze the day the process started.
    """
    return [*contradictions(), *gaps(), *facts()]
