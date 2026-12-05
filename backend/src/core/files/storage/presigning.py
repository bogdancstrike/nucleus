"""Presigned URLs for S3/MinIO: the browser talks to the store, never through the API.

A mixin for `ObjectStorage`, which supplies `_signer` (a boto3 client built
for the public endpoint) and `_bucket`. boto3 signs locally, so a URL costs
no network call.
"""

from __future__ import annotations

from typing import Any
from urllib.parse import quote

from src.core.files.storage.base import (
    CONNECT_TIMEOUT_SECONDS,
    READ_TIMEOUT_SECONDS,
    URL_TTL_SECONDS,
    SignedUrl,
)


def s3_client(address: str, *, access_key: str, secret_key: str, region: str):
    """A boto3 S3 client for one address, path-style, with short timeouts."""
    import boto3
    from botocore.config import Config as BotoConfig

    return boto3.client(
        "s3",
        endpoint_url=address,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        region_name=region,
        # Path-style addressing: `bucket.minio:9000` is not a hostname
        # that resolves, and virtual-host style is the boto3 default.
        config=BotoConfig(
            signature_version="s3v4", s3={"addressing_style": "path"},
            connect_timeout=CONNECT_TIMEOUT_SECONDS, read_timeout=READ_TIMEOUT_SECONDS,
            retries={"max_attempts": 2, "mode": "standard"},
        ),
    )


class PresignedUrls:
    """Upload and download URLs; the download's type and disposition are forced."""

    _signer: Any
    _bucket: str

    def _signed(self, operation: str, params: dict[str, Any], method: str) -> SignedUrl:
        url = self._signer.generate_presigned_url(
            operation, Params=params, ExpiresIn=URL_TTL_SECONDS, HttpMethod=method,
        )
        return SignedUrl(
            url=url,
            method=method,
            expires_in=URL_TTL_SECONDS,
            headers={"Content-Type": str(params.get("ContentType", ""))} if method == "PUT" else {},
        )

    def upload_url(self, key: str, *, content_type: str) -> SignedUrl:
        return self._signed(
            "put_object",
            {"Bucket": self._bucket, "Key": key, "ContentType": content_type},
            "PUT",
        )

    def download_url(self, key: str, *, filename: str = "", inline: bool = False) -> SignedUrl:
        from src.core.files.storage.keys import presentation

        params: dict[str, Any] = {"Bucket": self._bucket, "Key": key}
        # The browser saves (or shows) it under the name the person gave it
        # rather than the generated key. Whether it may be *shown* at all is
        # decided by `presentation`, and the content type is overridden with
        # it, so an object stored as `text/html` is never rendered from here.
        disposition, kind = presentation(filename or key.rsplit("/", 1)[-1], inline)
        params["ResponseContentType"] = kind
        params["ResponseContentDisposition"] = (
            f'{disposition}; filename="{quote(filename)}"' if filename else disposition
        )
        return self._signed("get_object", params, "GET")
