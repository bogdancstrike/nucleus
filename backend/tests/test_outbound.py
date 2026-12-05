"""User-configured outbound calls reach public addresses only (`core.http.outbound`)."""

from __future__ import annotations

import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from src.config import Config
from src.core.http import outbound


class _Recorder(BaseHTTPRequestHandler):
    seen: list[tuple[str, str, bytes]] = []

    def do_POST(self):  # noqa: N802 - the stdlib's name
        length = int(self.headers.get("Content-Length") or 0)
        _Recorder.seen.append((self.path, self.headers.get("Host", ""), self.rfile.read(length)))
        status = 302 if self.path.startswith("/moved") else 204
        self.send_response(status)
        if status == 302:
            self.send_header("Location", "http://127.0.0.1:1/elsewhere")
        self.end_headers()

    def log_message(self, *_args):  # quiet
        pass


@pytest.fixture()
def server():
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), _Recorder)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    _Recorder.seen = []
    yield httpd.server_address[1]
    httpd.shutdown()


def test_a_private_target_is_refused_before_any_connection(server):
    with pytest.raises(outbound.BlockedAddress):
        outbound.post_json(f"http://127.0.0.1:{server}/hook", b"{}", timeout=2)
    assert _Recorder.seen == []


def test_a_name_resolving_to_a_private_address_is_refused(monkeypatch, server):
    monkeypatch.setattr(
        socket, "getaddrinfo",
        lambda *_a, **_k: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.1.2.3", 80))],
    )
    with pytest.raises(outbound.BlockedAddress, match="private"):
        outbound.post_json("http://hooks.example.com/x", b"{}", timeout=2)


def test_an_unresolvable_name_is_refused(monkeypatch):
    def fail(*_a, **_k):
        raise socket.gaierror(socket.EAI_NONAME, "Name or service not known")

    monkeypatch.setattr(socket, "getaddrinfo", fail)
    with pytest.raises(outbound.BlockedAddress, match="does not resolve"):
        outbound.resolve_public("nowhere.example.com", 80)
    monkeypatch.setattr(socket, "getaddrinfo", lambda *_a, **_k: [])
    with pytest.raises(outbound.BlockedAddress, match="does not resolve"):
        outbound.resolve_public("nowhere.example.com", 80)


def test_the_connection_goes_to_the_checked_address_with_the_real_host(monkeypatch, server):
    """Resolved once and pinned: the name is not looked up again to connect."""
    monkeypatch.setattr(Config, "OUTBOUND_ALLOW_PRIVATE", True)
    monkeypatch.setattr(
        socket, "getaddrinfo",
        lambda *_a, **_k: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", server))],
    )
    status = outbound.post_json(
        f"http://hooks.example.com:{server}/hook?x=1", b'{"a": 1}', timeout=2,
        headers={"Content-Type": "application/json"},
    )
    assert status == 204
    assert _Recorder.seen == [("/hook?x=1", f"hooks.example.com:{server}", b'{"a": 1}')]


def test_a_redirect_is_reported_not_followed(monkeypatch, server):
    monkeypatch.setattr(Config, "OUTBOUND_ALLOW_PRIVATE", True)
    assert outbound.post_json(f"http://127.0.0.1:{server}/moved", b"{}", timeout=2) == 302
    assert len(_Recorder.seen) == 1


def test_public_literals_and_names_pass_the_save_time_check():
    outbound.refuse_private_host("93.184.215.14")
    outbound.refuse_private_host("hooks.example.com")
    assert outbound.literal_address("hooks.example.com") is None
    assert str(outbound.literal_address("127.1")) == "127.0.0.1"


def test_the_webhook_action_says_why_it_did_not_send(monkeypatch):
    from types import SimpleNamespace

    from src.services.automation.workflows import webhook

    from src.core.runtime import features
    from tests.patching import patch_package

    # Through the submodules, not the facade: a value set on the facade would
    # be left behind as a cached binding that later patches cannot reach.
    patch_package(monkeypatch, features, "job_allowed", lambda _key: True)
    rule = SimpleNamespace(id="r", name="n", severity="INFO", resource_type="ticket")
    match = SimpleNamespace(id="1", label="l", path="/p")
    monkeypatch.setattr(webhook, "_webhook_url", lambda raw: raw)
    from src.services.automation.workflows import signing

    monkeypatch.setattr(signing, "signing_key", lambda _session: None)  # no database here
    with pytest.raises(webhook.WebhookRefused, match="blocked"):
        webhook._webhook(None, rule=rule, match=match, config={"url": "http://127.0.0.1:1/x"})
    monkeypatch.setattr(outbound, "post_json", lambda *_a, **_k: 500)
    with pytest.raises(webhook.WebhookRefused, match="HTTP 500"):
        webhook._webhook(None, rule=rule, match=match, config={"url": "http://hooks.example.com/x"})
    monkeypatch.setattr(outbound, "post_json", lambda *_a, **_k: 200)
    assert webhook._webhook(None, rule=rule, match=match, config={"url": "http://hooks.example.com/x"}) == "POST 200"
