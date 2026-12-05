"""Keycloak (OIDC): where keys are fetched, which issuer is trusted, who may be provisioned."""

from __future__ import annotations

import os

from src.config.env import _flag, _int


class IdentitySettings:
    # ── Auth — Keycloak (OIDC) ───────────────────────────────────────────
    # Two URLs, not one, and the distinction is the whole reason this works in
    # Docker: keys are FETCHED over the internal network (`keycloak:8080`)
    # while the issuer is VALIDATED against the public address the browser
    # actually used (`localhost:8080`). Collapsing them breaks either the
    # container-to-container fetch or the issuer check.
    KEYCLOAK_INTERNAL_URL = os.getenv("KEYCLOAK_INTERNAL_URL", "http://localhost:8080")
    KEYCLOAK_PUBLIC_URL = os.getenv("KEYCLOAK_PUBLIC_URL", "http://localhost:8080")
    KEYCLOAK_REALM = os.getenv("KEYCLOAK_REALM", "template")
    KEYCLOAK_SPA_CLIENT_ID = os.getenv("KEYCLOAK_SPA_CLIENT_ID", "template-spa")
    KEYCLOAK_AUDIENCE = os.getenv("KEYCLOAK_AUDIENCE", "template-api")
    JWKS_CACHE_TTL = _int("JWKS_CACHE_TTL", 300)
    #: Accept a token whose clock is this far out, for container clock drift.
    JWT_LEEWAY_SECONDS = _int("JWT_LEEWAY_SECONDS", 30)
    #: Create a local profile row the first time a realm user signs in, so
    #: Keycloak stays the identity authority and the platform still owns the
    #: application-side profile (preferences, favourites, org membership).
    AUTO_PROVISION_USERS = _flag("AUTO_PROVISION_USERS", True)

    @classmethod
    def keycloak_issuer(cls) -> str:
        return f"{cls.KEYCLOAK_PUBLIC_URL.rstrip('/')}/realms/{cls.KEYCLOAK_REALM}"

    @classmethod
    def keycloak_jwks_url(cls) -> str:
        return (
            f"{cls.KEYCLOAK_INTERNAL_URL.rstrip('/')}/realms/{cls.KEYCLOAK_REALM}"
            "/protocol/openid-connect/certs"
        )
