"""A seeded person's preferences: appearance, formats and defaults, drawn at random."""

from __future__ import annotations

from typing import Any


def _preferences(rng) -> dict[str, Any]:
    """Varied on purpose, so every preference the settings page offers is exercised."""
    return {
                    "appearance": {
                        "theme": rng.pick(("light", "dark", "system")),
                        "density": rng.pick(("compact", "middle", "comfortable")),
                        # Never seeded collapsed: a demo persona who signs in to a
                        # rail of unlabelled icons reads it as the navigation being
                        # broken, not as a preference somebody set for them.
                        "sidebar_collapsed": False,
                    },
                    "formats": {
                        "date": rng.pick(("YYYY-MM-DD", "DD/MM/YYYY", "MM/DD/YYYY")),
                        "time": rng.pick(("24h", "12h")),
                        "number": rng.pick(("1 234,56", "1,234.56")),
                    },
                    "defaults": {
                        "page_size": rng.pick((10, 25, 50, 100)),
                        # `home` included, and first: it is the platform's own
                        # default now, so a seeded population where nobody has it
                        # would be a population that never exercises the page
                        # everybody actually arrives on.
                        "landing_page": rng.pick(
                            ("home", "dashboard", "tasks", "inbox", "projects")
                        ),
                    },
                }
