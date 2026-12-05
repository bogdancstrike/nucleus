"""Token verification against a fake realm: signatures, rotation, refusals (§58, §76): jwks refusals."""

from __future__ import annotations

import time

import pytest
from jose import jwt

from src.config import Config
from src.core import auth
from src.core.http.errors import UnauthorizedError
from tests.jwks_support import Realm, realm  # noqa: F401


def test_a_token_inside_the_leeway_is_accepted(realm):
    key = Realm("key-1")
    realm["keys"] = [key.public_jwk]

    # A few seconds of clock drift between containers must not sign everybody
    # out; that is what the leeway is for.
    claims = auth.verify_token(key.token(exp=int(time.time()) - 5))

    assert claims["sub"]


def test_a_token_for_another_audience_is_refused(realm):
    key = Realm("key-1")
    realm["keys"] = [key.public_jwk]

    with pytest.raises(UnauthorizedError):
        # A token minted for a different client of the same realm is not a
        # token for this API.
        auth.verify_token(key.token(aud="some-other-client"))


def test_a_token_from_another_issuer_is_refused(realm):
    key = Realm("key-1")
    realm["keys"] = [key.public_jwk]

    with pytest.raises(UnauthorizedError):
        # A correctly signed token from a realm we do not trust.
        auth.verify_token(key.token(iss="http://evil.example/realms/template"))


def test_a_malformed_or_unsigned_token_is_refused_before_any_fetch(realm):
    for token in ("", "not-a-jwt", "a.b.c"):
        with pytest.raises(UnauthorizedError):
            auth.verify_token(token)
    # And none of them cost a JWKS request: an unauthenticated flood must not
    # become traffic to Keycloak.
    assert realm["fetches"] == 0


def test_a_token_with_no_key_id_is_refused(realm):
    key = Realm("key-1")
    realm["keys"] = [key.public_jwk]
    token = jwt.encode(
        {"sub": "x", "exp": int(time.time()) + 60},
        key.private_jwk,
        algorithm="RS256",
    )

    with pytest.raises(UnauthorizedError) as raised:
        auth.verify_token(token)

    assert "key id" in str(raised.value).lower()


def test_an_unreachable_keycloak_is_a_401_rather_than_a_500(realm):
    key = Realm("key-1")
    realm["broken"] = True

    with pytest.raises(UnauthorizedError):
        auth.verify_token(key.token())

    # And the readiness probe says so, rather than reporting healthy while
    # nobody can sign in (§24).
    assert auth.auth_health()["status"] == "unavailable"


def test_the_readiness_probe_reports_the_keys_it_actually_holds(realm):
    key = Realm("key-1")
    realm["keys"] = [key.public_jwk]

    health = auth.auth_health()

    assert health["status"] == "healthy"
    assert health["issuer"] == Config.keycloak_issuer()
    assert health["realm"] == Config.KEYCLOAK_REALM


def test_the_role_comes_from_the_realm_roles_not_from_a_claim_anybody_can_set(realm):
    """Membership is Keycloak's; the *meaning* is the platform's (§12, §13).

    A token's `realm_access.roles` is a list Keycloak signed, and the mapping
    to a platform role code lives here — so a claim naming a role the platform
    does not have falls back to the least privilege rather than inventing one.
    """
    assert auth.role_from_claims({"realm_access": {"roles": ["administrator"]}}) == "ADMINISTRATOR"
    assert auth.role_from_claims({"realm_access": {"roles": ["manager"]}}) == "MANAGER"
    # An unmapped role, and no roles at all, both land on the viewer.
    assert auth.role_from_claims({"realm_access": {"roles": ["sysadmin-of-everything"]}}) == "VIEWER"
    assert auth.role_from_claims({}) == "VIEWER"


def test_the_highest_role_wins_when_a_person_holds_several(realm):
    # Keycloak lets a user hold both; the platform has to pick one, and picking
    # the *lower* would make a role assignment silently ineffective.
    assert (
        auth.role_from_claims({"realm_access": {"roles": ["viewer", "manager", "operator"]}})
        == "MANAGER"
    )
