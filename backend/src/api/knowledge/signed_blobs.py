"""Serving local-store bytes to whoever holds a signed link: public by design, the signature is the credential."""

from __future__ import annotations

from typing import Any

from src.core.http.errors import NotFoundError, ValidationError


def blob(app=None, operation: str = "", request=None, **_: Any):
    """Serve one object from the *local* store to the holder of a signed link.

    **Public by design and by necessity.** The signature in the URL is the
    credential, exactly as it is for a presigned S3 URL: a browser following a
    link — an `<img>`, an `<iframe>`, a download — cannot add a bearer header,
    which is the whole reason presigned URLs exist.
    `tests/test_endpoint_map.PUBLIC` records it with that reason, so the
    exemption is a decision somebody took rather than a decorator somebody
    forgot.

    Only the local store hands out these URLs. Against MinIO or S3 the bytes
    never come near this process and this is never called — which is why it
    refuses when object storage is configured rather than pretending to own
    keys it has never seen.

    It exists because the module docstring has promised it since it was
    written and nothing served it: with no `STORAGE_ENDPOINT` — which is how
    `make dev-api` runs — every download and every preview was a 404 at a URL
    the API had signed itself.
    """
    from flask import Response

    from src.core.files import storage

    args = request.args if request is not None else {}
    key = str(args.get("key") or "")
    signature = str(args.get("signature") or "")
    try:
        expires_at = int(args.get("expires") or 0)
    except (TypeError, ValueError) as exc:
        raise ValidationError("That link is not valid.") from exc
    if not key or not signature:
        raise ValidationError("That link is not valid.")

    store = storage.for_config()
    verify = getattr(store, "verify", None)
    if verify is None:
        raise NotFoundError(
            "This deployment serves files from object storage, not from here.",
            details={"store": getattr(store, "name", "unknown")},
        )

    # Expiry and signature, in that order, both from the store that signed it.
    verify(key, expires_at, signature)
    body = store.get(key)

    from urllib.parse import quote

    name = str(args.get("filename") or key.rsplit("/", 1)[-1])
    shown = str(args.get("inline") or "").lower() in ("1", "true", "yes")
    # `filename` and `inline` are not signed, so they must not be able to turn
    # a stored file into a page: `presentation` serves anything that is not a
    # plain image, PDF, text or media file as an octet-stream download.
    disposition, kind = storage.presentation(name, shown)
    return Response(
        body,
        mimetype=kind,
        headers={
            "Content-Disposition": f'{disposition}; filename="{quote(name)}"',
            "X-Content-Type-Options": "nosniff",
            # A signed link is a capability with an expiry; a cache that
            # outlived it would serve the object after the link stopped
            # working, which is the one thing the expiry is for.
            "Cache-Control": "private, max-age=60",
        },
    )
