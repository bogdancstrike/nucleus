"""Checks the API runs before it serves: no published secret outside development, no non-finite JSON numbers."""

from __future__ import annotations

from flask import Flask

from src.config import Config


def _refuse_non_finite_json(app: Flask) -> None:
    """Request bodies may not carry `NaN`, `Infinity` or a number like `1e400`.

    Python's `json` accepts all three (the last as `inf`), and they then reach
    validators written for numbers — `int(inf)` is an `OverflowError` nobody
    catches, a 500 for a typo. Refused at parse time, so every body reader
    (`json_body`, `get_json(silent=True)`) sees an invalid body instead.
    """
    import math

    base = type(app.json)

    def _reject(token: str):
        raise ValueError(f"{token} is not a JSON number")

    def _finite(token: str) -> float:
        value = float(token)
        if not math.isfinite(value):
            raise ValueError(f"{token} is out of range")
        return value

    class FiniteJSONProvider(base):  # type: ignore[misc, valid-type]
        def loads(self, s, **kwargs):
            kwargs.setdefault("parse_constant", _reject)
            kwargs.setdefault("parse_float", _finite)
            return super().loads(s, **kwargs)

    app.json = FiniteJSONProvider(app)


#: Environments in which the development defaults are acceptable.
DEVELOPMENT_ENVIRONMENTS = frozenset({"local", "dev", "development", "test", "load", "ci"})


#: The `SECRET_KEY` the code ships with.
DEFAULT_SECRET_KEY = "dev-only-change-me"


def refuse_unsafe_configuration() -> None:
    """Refuse to start a deployment that still uses the published secret.

    `SECRET_KEY` signs dashboard unlock grants, form challenges and local
    storage URLs; with the default from this repository anybody can forge
    them. Fine on a laptop, a startup error anywhere else.
    """
    environment = str(Config.ENVIRONMENT or "").strip().lower()
    if environment in DEVELOPMENT_ENVIRONMENTS:
        return
    if not Config.SECRET_KEY or Config.SECRET_KEY == DEFAULT_SECRET_KEY or len(Config.SECRET_KEY) < 16:
        raise RuntimeError(
            f"SECRET_KEY is unset, too short or the published default; set a random one "
            f"for ENVIRONMENT={Config.ENVIRONMENT!r}."
        )
