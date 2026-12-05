"""Token verification against a fake realm: signatures, rotation, refusals (§58, §76): jwks rotation."""

from __future__ import annotations

import time

import pytest

from src.config import Config
from src.core import auth
from src.core.http.errors import UnauthorizedError
from tests.jwks_support import Realm, realm  # noqa: F401


def test_a_token_signed_by_the_realm_verifies(realm):
    key = Realm("key-1")
    realm["keys"] = [key.public_jwk]

    claims = auth.verify_token(key.token())

    assert claims["preferred_username"] == "admin"
    assert claims["iss"] == Config.keycloak_issuer()
    # One fetch, on the first miss.
    assert realm["fetches"] == 1


def test_a_rotated_key_heals_itself_without_a_restart(realm):
    """The claim `_JwksCache` exists to make.

    Keycloak rotates the realm key; the next token carries a `kid` this process
    has never seen. One refresh on that miss is the difference between a
    rotation nobody notices and every signed-in person being refused until the
    API is restarted.
    """
    old = Realm("key-old")
    realm["keys"] = [old.public_jwk]
    assert auth.verify_token(old.token())["sub"]
    assert realm["fetches"] == 1

    # Keycloak rotates: a new key, published, and the old one retired.
    new = Realm("key-new")
    realm["keys"] = [new.public_jwk]

    claims = auth.verify_token(new.token())

    assert claims["preferred_username"] == "admin"
    # Exactly one further fetch — the miss on the unknown `kid`.
    assert realm["fetches"] == 2


def test_a_token_signed_by_a_retired_key_is_refused(realm):
    old = Realm("key-old")
    new = Realm("key-new")
    realm["keys"] = [new.public_jwk]

    with pytest.raises(UnauthorizedError) as raised:
        auth.verify_token(old.token())

    # Refused for the right reason: the key is gone, not the signature wrong.
    assert "unknown key" in str(raised.value).lower()


def test_a_second_token_reuses_the_cached_keys(realm):
    key = Realm("key-1")
    realm["keys"] = [key.public_jwk]

    auth.verify_token(key.token())
    auth.verify_token(key.token(jti="second"))

    # One fetch for both: a JWKS request per request would put Keycloak on the
    # hot path of every call the platform serves.
    assert realm["fetches"] == 1


def test_the_keys_are_refetched_once_the_cache_goes_stale(realm, monkeypatch):
    key = Realm("key-1")
    realm["keys"] = [key.public_jwk]
    auth.verify_token(key.token())

    monkeypatch.setattr(Config, "JWKS_CACHE_TTL", 0)
    auth.verify_token(key.token())

    # A rotation that happens while nothing is signing in must still be picked
    # up: the TTL is the other half of the self-heal.
    assert realm["fetches"] == 2


def test_a_signature_from_another_key_is_refused(realm):
    """The whole point of verification: a token the realm did not sign.

    Signed by an impostor whose JWKS advertises the *same* `kid`, which is the
    shape an attacker would send — a token that looks addressed to the right
    key and is not.
    """
    honest = Realm("key-1")
    impostor = Realm("key-1")
    realm["keys"] = [honest.public_jwk]

    with pytest.raises(UnauthorizedError) as raised:
        auth.verify_token(impostor.token())

    assert "verification failed" in str(raised.value).lower()


def test_an_expired_token_says_so_in_words_a_reader_can_act_on(realm):
    key = Realm("key-1")
    realm["keys"] = [key.public_jwk]

    with pytest.raises(UnauthorizedError) as raised:
        # Beyond the leeway, which exists for container clock drift and not for
        # yesterday.
        auth.verify_token(key.token(exp=int(time.time()) - Config.JWT_LEEWAY_SECONDS - 60))

    # The message the session-expired page shows (§34): what happened and what
    # to do, not "JWTError".
    assert "expired" in str(raised.value).lower()
    assert "sign in again" in str(raised.value).lower()
