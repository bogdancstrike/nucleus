"""Shared fixtures and helpers for the jwks tests."""

from __future__ import annotations

import base64
import time
from typing import Any

import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from jose import jwt

from tests.patching import patch_package
from src.config import Config
from src.core.data import cache
from src.core.auth import tokens
from src.core.auth import jwks


def _b64(value: int) -> str:
    """One RSA parameter, base64url as a JWK spells it."""
    raw = value.to_bytes((value.bit_length() + 7) // 8, "big")
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


class Realm:
    """A signing key and the JWKS document that publishes it."""

    def __init__(self, kid: str) -> None:
        self.kid = kid
        self._private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        numbers = self._private.public_key().public_numbers()
        self.public_jwk = {
            "kty": "RSA",
            "kid": kid,
            "use": "sig",
            "alg": "RS256",
            "n": _b64(numbers.n),
            "e": _b64(numbers.e),
        }
        private_numbers = self._private.private_numbers()
        self.private_jwk = {
            **self.public_jwk,
            "d": _b64(private_numbers.d),
            "p": _b64(private_numbers.p),
            "q": _b64(private_numbers.q),
            "dp": _b64(private_numbers.dmp1),
            "dq": _b64(private_numbers.dmq1),
            "qi": _b64(private_numbers.iqmp),
        }

    def token(self, **overrides: Any) -> str:
        claims = {
            "sub": "11111111-1111-1111-1111-111111111111",
            "iss": Config.keycloak_issuer(),
            "aud": Config.KEYCLOAK_AUDIENCE,
            "exp": int(time.time()) + 300,
            "iat": int(time.time()),
            "preferred_username": "admin",
            "email": "admin@nucleus.example",
            "realm_access": {"roles": ["administrator"]},
        }
        claims.update(overrides)
        return jwt.encode(claims, self.private_jwk, algorithm="RS256", headers={"kid": self.kid})


@pytest.fixture()
def realm(monkeypatch):
    """A realm whose keys `core/auth` fetches, and a count of the fetches.

    The count is the point of the fixture: "refreshes once on an unknown kid"
    and "does not refresh again for the next token" are the two halves of the
    rotation claim, and neither is observable without it.
    """
    state = {"keys": [], "fetches": 0}

    class Response:
        status_code = 200

        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict:
            return {"keys": list(state["keys"])}

    def fetch(url, timeout=None):  # noqa: ARG001 - mirrors requests.get
        assert url == Config.keycloak_jwks_url()
        state["fetches"] += 1
        if state.get("broken"):
            raise RuntimeError("keycloak is unreachable")
        return Response()

    monkeypatch.setattr(jwks.requests, "get", fetch)
    # A fresh cache per test: the module-level one carries whatever the last
    # test taught it, and a "rotation" that was really a stale hit would pass.
    keys = jwks._JwksCache()
    monkeypatch.setattr(tokens, "_jwks", keys)
    monkeypatch.setattr(jwks, "_jwks", keys)
    # And no Redis: this file is about the verification, not the cache around
    # it, and a hit would skip the whole path under test.
    patch_package(monkeypatch, cache, "get_json", lambda _key: None)
    patch_package(monkeypatch, cache, "set_json", lambda *_args, **_kwargs: None)
    return state
