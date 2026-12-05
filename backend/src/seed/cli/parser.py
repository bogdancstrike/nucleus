"""The seed command line's arguments."""

from __future__ import annotations

import argparse

from src.config import Config
from src.seed.cli.repair_flags import REPAIR_FLAGS


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m src.seed", description="Seed Nucleus demo data.")
    parser.add_argument(
        "--scale", default=Config.SEED_SCALE, choices=("full", "small"),
        help="how much data to generate (default: %(default)s)",
    )
    parser.add_argument(
        "--seed", type=int, default=Config.SEED_RANDOM_SEED,
        help="random seed; the same value reproduces the same graph (default: %(default)s)",
    )
    parser.add_argument("--reset", action="store_true", help="drop every table before seeding")
    parser.add_argument("--force", action="store_true", help="seed even if data is already present")
    parser.add_argument("--check", action="store_true", help="verify the existing dataset and exit")
    for flag, what in REPAIR_FLAGS:
        parser.add_argument(flag, action="store_true", help=what)
    parser.add_argument("--dry-run", action="store_true", help="build in memory, write nothing")
    parser.add_argument("--quiet", action="store_true", help="only print the summary line")
    return parser
