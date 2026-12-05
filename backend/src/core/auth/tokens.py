"""Access-token verification against the realm's JWKS, with a short claims cache."""

from __future__ import annotations

import hashlib
import time
from typing import Any

from jose import jwt
from jose.exceptions import JWTError

from src.config import Config
from src.core.http.errors import UnauthorizedError
from src.core.auth.jwks import _jwks


def verify_token(token: str) -> dict[str, Any]:
    """Verify signature, issuer, audience and expiry. Raises Unauthorized.

    Successful claims are cached in Redis until the JWT itself expires. The
    cache key is a SHA-256 digest, never the bearer token, so neither Redis keys
    nor values expose a reusable credential. Cache failure is only a miss.
    """
    if not token:
        raise UnauthorizedError("Authentication required.")

    from src.core.data import cache

    cache_key = _token_cache_key(token)
    cached = cache.get_json(cache_key)
    current_time = time.time()
    if isinstance(cached, dict) and _expiry(cached) > current_time:
        return cached

    try:
        header = jwt.get_unverified_header(token)
    except JWTError as exc:
        raise UnauthorizedError("Malformed authentication token.") from exc

    kid = header.get("kid")
    if not kid:
        raise UnauthorizedError("Token is missing a key id.")
    key = _jwks.get(kid)
    if key is None:
        raise UnauthorizedError("Token was signed by an unknown key.")

    try:
        claims = jwt.decode(
            token,
            key,
            algorithms=[key.get("alg", "RS256")],
            audience=Config.KEYCLOAK_AUDIENCE,
            issuer=Config.keycloak_issuer(),
            options={
                "verify_at_hash": False,
                # Keycloak puts the SPA client in `azp`, not `aud`; the audience
                # mapper supplies `aud`. Both are checked above.
                "leeway": Config.JWT_LEEWAY_SECONDS,
            },
        )
        seconds_left = int(_expiry(claims) - current_time)
        if seconds_left > 0:
            cache.set_json(cache_key, claims, ttl=seconds_left)
        return claims
    except JWTError as exc:
        message = str(exc)
        if "expired" in message.lower():
            raise UnauthorizedError("Your session has expired. Sign in again.") from exc
        raise UnauthorizedError(f"Token verification failed: {message}") from exc


def _token_cache_key(token: str) -> str:
    digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
    return f"{Config.SERVICE_NAME}:auth:token:{digest}"


def _expiry(claims: dict[str, Any]) -> float:
    try:
        return float(claims.get("exp") or 0)
    except (TypeError, ValueError):
        return 0.0
