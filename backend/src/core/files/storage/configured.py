"""Choosing the store from configuration: object storage when an endpoint is set, the local directory otherwise."""

from __future__ import annotations

from src.config import Config
from src.core.files.storage.base import Storage
from src.core.files.storage.object_storage import ObjectStorage
from src.core.files.storage.local import LocalStorage


_store: Storage | None = None


def for_config(*, reset: bool = False) -> Storage:
    """The store this deployment is configured for, built once.

    Object storage when an endpoint is configured, the local directory
    otherwise. Nothing above this module knows which it got — which is the
    point of the interface, and what makes swapping MinIO for S3 a change to
    the environment rather than to the code.
    """
    global _store
    if _store is not None and not reset:
        return _store

    if Config.STORAGE_ENDPOINT:
        store = ObjectStorage(
            endpoint=Config.STORAGE_ENDPOINT,
            bucket=Config.STORAGE_BUCKET,
            access_key=Config.STORAGE_ACCESS_KEY,
            secret_key=Config.STORAGE_SECRET_KEY,
            region=Config.STORAGE_REGION,
            public_endpoint=Config.STORAGE_PUBLIC_ENDPOINT,
        )
        store.ensure_bucket()
        _store = store
    else:
        _store = LocalStorage(
            Config.STORAGE_DIR, secret=Config.SECRET_KEY, prefix=Config.API_PREFIX
        )
    return _store
