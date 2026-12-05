"""Reusable field cleaners for `core.utils.validation` schemas.

Each factory returns a `(value, ctx) -> cleaned` function. Messages are
always the caller's: they are what the client shows, so a schema keeps the
exact wording its endpoint has always answered with.
"""

from __future__ import annotations

from typing import Any, NoReturn

from src.core.http.errors import ValidationError


def fail(message: str, **details: Any) -> NoReturn:
    raise ValidationError(message, details=details or None)


def collapse(value: Any) -> str:
    """Whitespace runs to one space, ends trimmed."""
    return " ".join(str(value or "").split())


def blank(value: Any) -> bool:
    return value is None or value == ""


def text(limit: int | None = None, *, squash: bool = False, empty: Any = "",
         required: str | None = None, details: dict[str, Any] | None = None,
         fallback: str | None = None):
    """Trimmed text cut to `limit`; empty is `empty`, or refused with `required`."""

    def clean(value: Any, ctx=None) -> Any:
        if isinstance(value, (dict, list, bool)):
            # str() would store `{'a': 1}` or "True" as somebody's title.
            name = getattr(ctx, "field", "") or "value"
            raise ValidationError(f"{name} must be text.", details={"field": name})
        raw = value if fallback is None else (value or fallback)
        out = collapse(raw) if squash else str(raw or "").strip()
        if not out:
            if required is not None:
                raise ValidationError(required, details=details)
            return empty
        return out[:limit] if limit else out

    return clean


def safe_link(raw: Any, *, field: str = "link", images: bool = False) -> str:
    """A link the browser may follow: an in-app path or an http(s) address.

    Stored links are rendered as `<a href>` (or `<img src>`) for other people,
    so `javascript:` — or `data:text/html`, or `//evil.example` — is stored XSS
    waiting for a click. `images=True` also accepts a `data:image/...` URL,
    which is what generated avatars are and which an `<img>` cannot execute.
    """
    from urllib.parse import urlparse

    value = str(raw or "").strip()
    if not value:
        return value
    if value.startswith("/") and not value.startswith(("//", "/\\")):
        return value
    lowered = value.lower()
    if images and lowered.startswith("data:image/"):
        return value
    parsed = urlparse(value)
    if parsed.scheme in ("http", "https") and parsed.netloc:
        return value
    raise ValidationError(
        f"{field} must be a path inside the app or an http(s) address.",
        details={"field": field},
    )


def bounded_name(field: str = "name", maximum: int = 200):
    """Collapsed text of 1..maximum characters; longer is refused, not cut."""

    def clean(value: Any, ctx=None) -> str:
        out = collapse(value)
        if not out or len(out) > maximum:
            fail(f"{field} must contain 1 to {maximum} characters", field=field)
        return out

    return clean


def optional(cleaner):
    """`None` for an empty value, otherwise `cleaner`."""
    return lambda value, ctx=None: None if blank(value) else cleaner(value, ctx)


def string_of(value: Any, *, field: str) -> str:
    """Text, "" for null — a 400 for anything else (not `str({"a": 1})`)."""
    if value is not None and not isinstance(value, str):
        raise ValidationError(f"{field} must be text.", details={"field": field})
    return value or ""
