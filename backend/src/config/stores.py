"""Where data lives: PostgreSQL, Redis and object storage."""

from __future__ import annotations

import os
from urllib.parse import urlsplit as _urlsplit

from src.config.env import _flag, _int


class StoreSettings:
    # ── Database ─────────────────────────────────────────────────────────
    DATABASE_URL = os.getenv(
        "DATABASE_URL", "postgresql+psycopg2://platform:platform@localhost:5432/platform"
    )
    DB_POOL_SIZE = _int("DB_POOL_SIZE", 10)
    DB_MAX_OVERFLOW = _int("DB_MAX_OVERFLOW", 20)
    DB_POOL_TIMEOUT = _int("DB_POOL_TIMEOUT", 30)
    DB_ECHO = _flag("DB_ECHO", False)

    # ── Redis (cache; optional — the app degrades to no-cache) ───────────
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    CACHE_ENABLED = _flag("CACHE_ENABLED", True)
    CACHE_TTL_SECONDS = _int("CACHE_TTL_SECONDS", 30)

    # QF's ETL module builds a Redis connection pool at *import* time from
    # these three attributes, and `framework.app.runner` imports it whether or
    # not the ETL is enabled. Deriving them from REDIS_URL keeps one source of
    # truth: setting REDIS_URL alone must never leave QF pointed elsewhere.
    # The pool is lazy, so nothing connects until something asks it to — which
    # in this template is never.
    _redis = _urlsplit(os.getenv("REDIS_URL", "redis://localhost:6379/0"))
    REDIS_HOST = _redis.hostname or "localhost"
    REDIS_PORT = _redis.port or 6379
    REDIS_DB = int((_redis.path or "/0").lstrip("/") or 0)

    # ── Storage (file manager) ───────────────────────────────────────────
    # ── Object storage (§20, §29, §30) ───────────────────────────────────
    #
    # An S3-compatible endpoint when one is configured — MinIO in the compose
    # stack — and the local directory otherwise, so `python main.py` works
    # with nothing else running. `core/files/storage.for_config` picks between them
    # and nothing above it knows which it got.
    STORAGE_DIR = os.getenv("STORAGE_DIR", "/app/backend/var/storage")
    STORAGE_ENDPOINT = os.getenv("STORAGE_ENDPOINT", "")
    #: The address the *browser* uses. A presigned URL signed for
    #: `http://minio:9000` is a URL no browser outside Docker can resolve —
    #: the same two-address problem Keycloak has, for the same reason.
    STORAGE_PUBLIC_ENDPOINT = os.getenv("STORAGE_PUBLIC_ENDPOINT", "")
    STORAGE_BUCKET = os.getenv("STORAGE_BUCKET", "nucleus")
    STORAGE_ACCESS_KEY = os.getenv("STORAGE_ACCESS_KEY", "")
    STORAGE_SECRET_KEY = os.getenv("STORAGE_SECRET_KEY", "")
    STORAGE_REGION = os.getenv("STORAGE_REGION", "us-east-1")
    MAX_UPLOAD_MB = _int("MAX_UPLOAD_MB", 25)
    #: The largest request body the API reads at all (Flask's
    #: `MAX_CONTENT_LENGTH`; larger is a 413 before it is parsed). Above the
    #: through-the-API upload limit so that limit can still answer in words.
    MAX_REQUEST_MB = _int("MAX_REQUEST_MB", MAX_UPLOAD_MB + 1)
