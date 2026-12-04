"""Who may impersonate whom (the rule lives in `core.auth.impersonation`, which
the `X-Impersonate-User` header path applies too)."""

from __future__ import annotations

from src.core.auth.impersonation import IMPERSONATE_PERMISSION, _may_impersonate, _role_rank

__all__ = ["IMPERSONATE_PERMISSION", "_may_impersonate", "_role_rank"]
