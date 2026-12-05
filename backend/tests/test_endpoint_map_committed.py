"""`maps/endpoint.json` is the API surface, so this is where it gets checked: endpoint map committed."""

from __future__ import annotations

import re

from tests.patching import patch_package
from src.api import endpoint_map
from src.api import endpoint_routes
from src.config import Config
from tests.endpoint_map_support import PUBLIC, _concrete  # noqa: F401


def test_the_committed_map_is_valid():
    endpoint_map.verify()


def test_namespace_matches_the_api_prefix():
    """QF mounts a namespace at `/{name}`; nothing else ties it to the prefix."""
    endpoint_map.check_prefix(Config.API_PREFIX)
    assert Config.API_PREFIX.strip("/") in {ns["name"] for ns in endpoint_routes.namespaces()}


def test_every_endpoint_is_mounted(app):
    mounted = {str(rule) for rule in app.url_map.iter_rules()}
    for route in endpoint_routes.routes():
        assert route["url"] in mounted, route["operation"]


def test_every_endpoint_is_documented(client):
    """The map, the URL map and the Swagger document describe one API."""
    spec = client.get("/swagger.json").get_json()
    documented = set(spec["paths"])
    for route in endpoint_routes.routes():
        # The Api carries no prefix of its own, so a Swagger path is the whole
        # URL — namespace segment included. Flask spells typed path parameters
        # as `<uuid:id>` while OpenAPI spells every parameter as `{id}`.
        expected = re.sub(r"<(?:[^:>]+:)?([^>]+)>", r"{\1}", route["url"])
        assert expected in documented, route["operation"]


def test_routes_expose_their_handler():
    for route in endpoint_routes.routes():
        module, _, function = route["handler"].partition(":")
        assert module.startswith("src.api.")
        assert function


def test_every_endpoint_refuses_an_anonymous_request(client):
    """The security property no per-endpoint test suite can promise.

    Each endpoint's own test asserts its 401 — when somebody wrote one. This
    asserts it for *all* of them, from the map, so an endpoint added tomorrow
    is covered by being in the map rather than by being remembered.
    """
    leaked = []
    for route in endpoint_routes.routes():
        if route["url"] in PUBLIC:
            continue
        url = _concrete(route["url"])
        for method in route["methods"]:
            response = client.open(url, method=method)
            # 401 for "no token". A 404 or 405 would mean this sweep is not
            # reaching the handler and is therefore proving nothing.
            if response.status_code != 401:
                leaked.append(f"{method} {url} → {response.status_code}")
    assert leaked == []


def test_a_signed_link_is_the_credential_and_an_unsigned_one_is_not(
    client, tmp_path, monkeypatch
):
    """The one public endpoint that serves *data* rather than metadata.

    Its exemption is only honest if the signature is actually checked — an
    endpoint on the public list that reads a query parameter and hands back
    bytes would be an open object store. So: a valid link works, a tampered
    one does not, an expired one does not, and a missing one does not.
    """
    import time

    from src.core.files import storage

    # A store of this test's own, installed as the configured one: the
    # directory in the configuration belongs to the container image, and
    # `for_config()` would try to create it.
    store = storage.LocalStorage(
        str(tmp_path / "objects"), secret="test-secret", prefix=Config.API_PREFIX
    )
    patch_package(monkeypatch, storage, "_store", store)

    key = "probe/blob-endpoint.txt"
    store.put(key, b"the bytes", content_type="text/plain")
    try:
        expires = int(time.time()) + 300
        signature = store.sign(key, expires)
        base = f"{Config.API_PREFIX}/api/files/blob?key={key}"

        good = client.get(f"{base}&expires={expires}&signature={signature}")
        assert good.status_code == 200
        assert good.data == b"the bytes"
        # Saved by default, shown only when asked (§20).
        assert good.headers["Content-Disposition"].startswith("attachment")
        shown = client.get(f"{base}&expires={expires}&signature={signature}&inline=1")
        assert shown.headers["Content-Disposition"].startswith("inline")

        # A tampered signature, a tampered key, an expired link, and no link
        # at all — each refused, and none with a 500.
        # Flipped, never set: a signature that already ended in "0" made the
        # "tampered" one identical to the real one, once run in sixteen.
        tampered = signature[:-1] + ("1" if signature[-1] == "0" else "0")
        assert client.get(f"{base}&expires={expires}&signature={tampered}").status_code == 400
        assert client.get(
            f"{Config.API_PREFIX}/api/files/blob?key=probe/other.txt"
            f"&expires={expires}&signature={signature}"
        ).status_code == 400
        stale = int(time.time()) - 10
        assert client.get(
            f"{base}&expires={stale}&signature={store.sign(key, stale)}"
        ).status_code == 400
        assert client.get(f"{Config.API_PREFIX}/api/files/blob").status_code == 400
    finally:
        store.delete(key)
