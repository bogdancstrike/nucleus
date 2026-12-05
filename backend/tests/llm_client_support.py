"""Shared fixtures and helpers for the llm client tests."""

from __future__ import annotations

import json

from src.core import llm


class _Resp:
    def __init__(self, status=200, body=None, lines=None):
        self.status_code = status
        self._body = body
        self._lines = lines or []
        self.closed = False

    def json(self):
        if isinstance(self._body, Exception):
            raise self._body
        return self._body

    def iter_lines(self, decode_unicode=True):
        for line in self._lines:
            if isinstance(line, Exception):
                raise line
            yield line

    def close(self):
        self.closed = True


class _Session:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.sent: list[dict] = []

    def post(self, url, headers=None, json=None, timeout=None, stream=False):
        self.sent.append({"url": url, "headers": headers, "json": json, "stream": stream})
        r = self.responses.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


def _client(*responses):
    session = _Session(*responses)
    return llm.GatewayClient("http://gw/v1/", "k-secret", "nucleus-chat", reasoning_effort="low",
                             timeout=5, session=session), session


def _sse(obj):
    return "data: " + json.dumps(obj)
