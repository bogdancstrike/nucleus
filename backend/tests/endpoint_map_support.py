"""Shared fixtures and helpers for the endpoint map tests."""

from __future__ import annotations

import json
import re


#: The endpoints an anonymous caller may reach, and why each one has to be.
#:
#: A list somebody has to add to on purpose. Authentication on 154 endpoints is
#: 154 decorators, and a route that forgets one is not visibly different from a
#: route that has one — it answers, with data, to nobody in particular. The
#: sweep below is what turns that from a review question into a failing test
#: (§76).
PUBLIC: dict[str, str] = {
    "/platform/health/live": "a liveness probe an orchestrator calls with no credential",
    "/platform/health/ready": "a readiness probe, same",
    "/platform/health/status": "the dependency summary the compose stack waits on",
    "/platform/meta/app": (
        "the OIDC coordinates the SPA needs to *start* a login, which it cannot "
        "have obtained by logging in"
    ),
    "/platform/api/files/blob": (
        "a signed link's own credential is its signature — a browser following "
        "an <img>, an <iframe> or a download cannot add a bearer header, which "
        "is the whole reason presigned URLs exist. Only the local store issues "
        "these, and `files.blob` refuses when object storage is configured"
    ),
    "/platform/public/forms/<string:slug>": (
        "a published intake form is answered by people who have no account — "
        "an INTERNAL one still refuses them, inside the handler"
    ),
    "/platform/public/dashboards/<string:token>": (
        "whether a public dashboard link needs a password — read by a page that "
        "has no account; the token in the path is the credential"
    ),
    "/platform/public/dashboards/<string:token>/view": (
        "the published dashboard itself, read-only and rate-limited; a password "
        "link refuses it without a grant from /unlock"
    ),
    "/platform/public/dashboards/<string:token>/unlock": (
        "exchanges a link's password for a short-lived signed grant; "
        "rate-limited per address"
    ),
    "/platform/public/automations/hooks/<string:token>": (
        "a workflow's webhook trigger: the unguessable token in the address is "
        "the credential, and it only runs the one workflow minted with it"
    ),
    "/platform/public/forms/<string:slug>/submit": (
        "the same form's answer; rate-limited per address and guarded by a "
        "signed challenge and a honeypot rather than a token"
    ),
}


def _concrete(url: str) -> str:
    """One mounted path with its parameters filled in.

    The value only has to be *shaped* right: every endpoint under test refuses
    the request before it looks at a parameter, and one that did not would be
    the finding.
    """
    url = re.sub(r"<uuid:[^>]+>", "11111111-1111-1111-1111-111111111111", url)
    return re.sub(r"<(?:[^:>]+:)?[^>]+>", "probe", url)


def _write(tmp_path, document):
    target = tmp_path / "endpoint.json"
    target.write_text(json.dumps(document))
    return target


def _base(**overrides):
    endpoint = {
        "namespace": "platform",
        "operation_name": "probe",
        "model_name": "Empty",
        "request_method": ["GET"],
        "api_url": "/probe",
        "exec_method": {"module_name": "src.api.platform.health", "method_name": "liveness"},
    }
    endpoint.update(overrides)
    return {
        "namespaces": [{"name": "platform", "description": "test"}],
        "models": {"Empty": {}},
        "endpoints": [endpoint],
    }
