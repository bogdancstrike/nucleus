"""Runtime settings, read once from the environment.

Every value has a working default so `python main.py` starts against a local
Postgres without a `.env` file. Compose overrides what it needs to.
"""

from __future__ import annotations

from src.config.ai import AiSettings
from src.config.identity import IdentitySettings
from src.config.service import ServiceSettings
from src.config.stores import StoreSettings


class Config(ServiceSettings, StoreSettings, IdentitySettings, AiSettings):
    """Every setting, by area (see the modules of this package). Read as
    `Config.NAME`; tests override with `monkeypatch.setattr(Config, ...)`."""
