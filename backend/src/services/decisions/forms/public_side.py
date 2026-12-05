"""The public form: the challenge, the live form, answers and files."""

from __future__ import annotations

import hashlib
import hmac
import random
import time
from typing import Any

from sqlalchemy import select

from src.config import Config
from src.core.http.errors import NotFoundError, UnauthorizedError, ValidationError
from src.models.decisions.forms import IntakeForm
from src.services.decisions.forms.field_checks import CHALLENGE_TTL, DEFAULT_SETTINGS, MANAGE
from src.services.decisions.forms.field_checker import HONEYPOT


def _sign(payload: str) -> str:
    return hmac.new(Config.SECRET_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()[:32]


def challenge(slug: str) -> dict[str, Any]:
    import secrets

    a, b = random.randint(2, 9), random.randint(2, 9)
    expires = int(time.time()) + CHALLENGE_TTL
    # A nonce, so two challenges with the same sum issued in the same second
    # are still two challenges — each one is spent on use (`_spend_challenge`).
    nonce = secrets.token_hex(6)
    payload = f"{slug}:{a + b}:{expires}:{nonce}"
    return {"question": f"What is {a} + {b}?", "token": f"{expires}.{nonce}.{_sign(payload)}"}


def _check_challenge(slug: str, token: Any, answer: Any) -> None:
    try:
        expires_raw, nonce, signature = str(token).split(".", 2)
        expires = int(expires_raw)
        expected = _sign(f"{slug}:{int(str(answer).strip())}:{expires}:{nonce}")
    except (TypeError, ValueError) as exc:
        raise ValidationError("Answer the question to show you are a person.",
                              details={"field": "captcha"}) from exc
    if expires < time.time() or not hmac.compare_digest(expected, signature):
        raise ValidationError("That answer is not right — try again.", details={"field": "captcha"})


def _spend_challenge(token: Any) -> None:
    """One solved challenge, one accepted submission.

    A solved challenge was otherwise good for every submission a script made
    until it expired. Spent only once the answers are accepted, so somebody
    correcting a field keeps their challenge. Remembered in Redis for the
    challenge's lifetime; without Redis the expiry is the only limit.
    """
    from src.core.data import cache

    signature = str(token).rsplit(".", 1)[-1]
    if cache.incr(f"form-challenge:{signature}", ttl=CHALLENGE_TTL) > 1:
        raise ValidationError("That question was already answered — load the form again.",
                              details={"field": "captcha"})


def _live(session, slug: str, principal) -> IntakeForm:
    row = session.scalars(select(IntakeForm).where(IntakeForm.slug == str(slug).lower(),
                                                   IntakeForm.deleted_at.is_(None))).first()
    if row is None or row.status == "DRAFT" and not (principal and principal.can(MANAGE)):
        raise NotFoundError("This form does not exist.")
    settings = {**DEFAULT_SETTINGS, **(row.settings or {})}
    if settings["visibility"] == "INTERNAL" and principal is None:
        raise UnauthorizedError("Sign in to use this form.", details={"visibility": "INTERNAL"})
    return row


def public_form(session, slug: str, *, principal) -> dict[str, Any]:
    row = _live(session, slug, principal)
    settings = {**DEFAULT_SETTINGS, **(row.settings or {})}
    return {
        "name": row.name, "slug": row.slug, "description": row.description or "",
        "status": row.status, "open": row.status == "PUBLISHED",
        "fields": [{key: value for key, value in field.items() if key != "map_to"} for field in row.fields or []],
        "submit_label": settings["submit_label"], "visibility": settings["visibility"],
        "challenge": challenge(row.slug) if settings["captcha"] and principal is None else None,
        "honeypot": HONEYPOT,
    }
