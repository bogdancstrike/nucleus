"""Seeding, observability, the LiteLLM gateway and the document-conversion service."""

from __future__ import annotations

import os

from src.config.env import _flag, _int


class AiSettings:
    # ── Seeding ──────────────────────────────────────────────────────────
    SEED_DEMO = _flag("SEED_DEMO", True)
    SEED_SCALE = os.getenv("SEED_SCALE", "full")  # full | small
    SEED_RANDOM_SEED = _int("SEED_RANDOM_SEED", 20260101)

    # ── Observability ────────────────────────────────────────────────────
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    ENABLE_TRACING = _flag("ENABLE_TRACING", False)
    OTLP_ENDPOINT = os.getenv("QSINT_OTLP_ENDPOINT", "")

    # ── AI (§41–46) — the LiteLLM gateway, OpenAI-compatible ─────────────
    # The backend never holds a provider key: it calls the gateway with the
    # gateway's own key. `LLM_MODE=fake` (or no key at all) swaps in a scripted,
    # deterministic client so tests and key-less laptops never reach a model.
    LLM_BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:4001/v1")
    LLM_API_KEY = os.getenv("LLM_API_KEY", "")
    LLM_MODEL = os.getenv("LLM_MODEL", "nucleus-chat")
    LLM_EMBEDDING_MODEL = os.getenv("LLM_EMBEDDING_MODEL", "nucleus-embed")
    LLM_REASONING_EFFORT = os.getenv("LLM_REASONING_EFFORT", "low")
    LLM_MODE = os.getenv("LLM_MODE", "auto")  # auto | real | fake
    LLM_TIMEOUT_SECONDS = _int("LLM_TIMEOUT_SECONDS", 90)
    LLM_MAX_OUTPUT_TOKENS = _int("LLM_MAX_OUTPUT_TOKENS", 4000)
    #: Requests per user per minute across every AI endpoint.
    LLM_RATE_PER_MINUTE = _int("LLM_RATE_PER_MINUTE", 20)
    #: Hard cap on one model call's *total* duration, streaming included. Real
    #: money: tests and load runs must never wait on a model, so those profiles
    #: default to 3 seconds; normal use to 30.
    LLM_MAX_SECONDS = float(
        os.getenv("LLM_MAX_SECONDS", "")
        or (3 if os.getenv("ENVIRONMENT", "local") in ("test", "load") else 30)
    )
    #: The whole of one assistant turn — every model call and tool round in
    #: it (a Data-mode turn can make six). Past it the turn stops calling the
    #: model and returns what it has, with a note. Equal to the per-call cap in
    #: the test/load profiles, so a load test's turn is one call at most.
    LLM_TURN_MAX_SECONDS = float(
        os.getenv("LLM_TURN_MAX_SECONDS", "")
        or (LLM_MAX_SECONDS if os.getenv("ENVIRONMENT", "local") in ("test", "load") else 45)
    )
    #: Model calls in flight at once, per worker process. A call that cannot get
    #: a slot within LLM_MAX_SECONDS fails cleanly as busy.
    LLM_MAX_CONCURRENCY = _int("LLM_MAX_CONCURRENCY", 4)
    #: Honour `X-Nucleus-LLM: fake` on a request (load tests). Off by default.
    LLM_ALLOW_FAKE_HEADER = _flag("LLM_ALLOW_FAKE_HEADER", False)

    # ── Document conversion (§44) — the isolated Docling service ─────────
    # Bytes in, sections with pages out; no route to the database or storage.
    DOCLING_URL = os.getenv("DOCLING_URL", "http://localhost:8091")
    DOCLING_TIMEOUT_SECONDS = _int("DOCLING_TIMEOUT_SECONDS", 330)
