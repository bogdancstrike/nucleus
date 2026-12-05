"""Public and embeddable dashboard links (§25), with expiry and passwords: dashboard links lifecycle."""

from __future__ import annotations

from datetime import timedelta
from uuid import uuid4

import pytest

from src.core.utils.clock import now
from tests.dashboard_links_support import (  # noqa: F401
    PREFIX,
    PUBLIC,
    _fresh_limits,
    _link,
    dashboard,
    headers,
)

pytestmark = pytest.mark.database


def test_links_need_a_token(client):
    assert client.get(f"{PREFIX}/api/dashboards/{uuid4()}/links").status_code == 401


def test_an_open_link_serves_every_widget_answered(client, headers, dashboard):
    link = _link(client, headers, dashboard, label="Board pack")
    assert link["status"] == "ACTIVE" and link["has_password"] is False
    assert link["path"] == f"/share/dashboards/{link['token']}"

    meta = client.get(f"{PUBLIC}/{link['token']}").get_json()
    assert meta["has_password"] is False
    view = client.get(f"{PUBLIC}/{link['token']}/view")
    assert view.status_code == 200, view.get_json()
    body = view.get_json()
    types = {w["title"]: w["data"]["type"] for w in body["widgets"]}
    assert types == {
        "Tickets": "metrics", "Orders": "metrics", "By status": "chart", "Over time": "chart",
        "Heat": "chart", "Latest": "rows", "Newest": "rows", "My mail": "private", "Odd period": "chart",
    }
    over_time = next(w for w in body["widgets"] if w["title"] == "Over time")["data"]
    assert over_time["chart"] == "line"
    assert over_time["result"]["measures"][0]["aggregation"] == "sum"
    latest = next(w for w in body["widgets"] if w["title"] == "Latest")["data"]
    assert latest["table"] is True and len(latest["columns"]) == 3
    assert body["dashboard"]["owner"] == "Ada Administrator"

    listed = client.get(f"{PREFIX}/api/dashboards/{dashboard}/links", headers=headers).get_json()
    assert listed["items"][0]["view_count"] == 1
    assert listed["can_publish"] is True


def test_a_password_link_needs_a_grant_and_a_new_password_lapses_it(client, headers, dashboard):
    link = _link(client, headers, dashboard, password="opensesame",
                 expires_at=(now() + timedelta(days=3)).isoformat())
    assert link["has_password"] is True and link["expires_at"]
    assert client.get(f"{PUBLIC}/{link['token']}").get_json()["has_password"] is True

    locked = client.get(f"{PUBLIC}/{link['token']}/view")
    assert locked.status_code == 401
    assert locked.get_json()["details"]["reason"] == "password_required"
    wrong = client.post(f"{PUBLIC}/{link['token']}/unlock", json={"password": "nope"})
    assert wrong.status_code == 401
    assert wrong.get_json()["details"]["reason"] == "wrong_password"
    grant = client.post(f"{PUBLIC}/{link['token']}/unlock", json={"password": "opensesame"}).get_json()["grant"]
    assert client.get(f"{PUBLIC}/{link['token']}/view", headers={"X-Share-Grant": grant}).status_code == 200
    assert client.get(f"{PUBLIC}/{link['token']}/view", headers={"X-Share-Grant": "forged"}).status_code == 401

    client.put(f"{PREFIX}/api/dashboards/{dashboard}/links/{link['id']}", json={"password": "a-new-secret"},
               headers=headers)
    assert client.get(f"{PUBLIC}/{link['token']}/view", headers={"X-Share-Grant": grant}).status_code == 401
    # Taking the password off opens it, and old grants are irrelevant.
    opened = client.put(f"{PREFIX}/api/dashboards/{dashboard}/links/{link['id']}", json={"password": ""},
                        headers=headers).get_json()
    assert opened["has_password"] is False
    assert client.post(f"{PUBLIC}/{link['token']}/unlock", json={}).get_json() == {"grant": None, "expires_in": None}
    assert client.get(f"{PUBLIC}/{link['token']}/view").status_code == 200


def test_revoked_and_expired_links_are_gone(client, headers, dashboard):
    link = _link(client, headers, dashboard)
    revoked = client.delete(f"{PREFIX}/api/dashboards/{dashboard}/links/{link['id']}", headers=headers).get_json()
    assert revoked["status"] == "REVOKED"
    gone = client.get(f"{PUBLIC}/{link['token']}/view")
    assert gone.status_code == 410
    assert gone.get_json()["details"]["reason"] == "revoked"
    assert client.put(f"{PREFIX}/api/dashboards/{dashboard}/links/{link['id']}", json={"label": "x"},
                      headers=headers).status_code == 400
    assert client.delete(f"{PREFIX}/api/dashboards/{dashboard}/links/{link['id']}", headers=headers).status_code == 200

    from src.core.data.db import session_scope
    from src.models.records_analytics import DashboardLink

    expiring = _link(client, headers, dashboard)
    with session_scope() as session:
        session.get(DashboardLink, expiring["id"]).expires_at = now() - timedelta(minutes=1)
    expired = client.get(f"{PUBLIC}/{expiring['token']}")
    assert expired.status_code == 410
    assert expired.get_json()["details"]["reason"] == "expired"
    assert client.get(f"{PUBLIC}/no-such-token/view").status_code == 404
    assert client.get(f"{PUBLIC}/{'x' * 70}").status_code == 404


def test_embedding_follows_the_allowed_origins(client, headers, dashboard):
    closed = _link(client, headers, dashboard)
    refused = client.get(f"{PUBLIC}/{closed['token']}/view?embed_origin=https://intranet.example")
    assert refused.status_code == 403
    assert refused.get_json()["details"]["reason"] == "origin_not_allowed"

    listed = _link(client, headers, dashboard, allow_embed=True, allowed_origins=["https://intranet.example/"])
    assert listed["allowed_origins"] == ["https://intranet.example"]
    assert client.get(f"{PUBLIC}/{listed['token']}/view?embed_origin=https://intranet.example").status_code == 200
    assert client.get(f"{PUBLIC}/{listed['token']}/view?embed_origin=https://evil.example").status_code == 403
    assert client.get(f"{PUBLIC}/{listed['token']}/view?embed_origin=nonsense").status_code == 403
    anywhere = _link(client, headers, dashboard, allow_embed=True)
    assert client.get(f"{PUBLIC}/{anywhere['token']}/view?embed_origin=https://any.example").get_json()["link"]["embedded"] is True


@pytest.mark.parametrize("body,field", [
    ({"expires_at": "soon"}, "expires_at"),
    ({"expires_at": "2001-01-01"}, "expires_at"),
    ({"password": "abc"}, "password"),
    ({"password": "x" * 129}, "password"),
    ({"allowed_origins": "https://a.example"}, "allowed_origins"),
    ({"allowed_origins": ["ftp://a.example"]}, "allowed_origins"),
    ({"allowed_origins": [f"https://{i}.example" for i in range(11)]}, "allowed_origins"),
])
def test_a_bad_link_is_refused_and_names_its_field(client, headers, dashboard, body, field):
    response = client.post(f"{PREFIX}/api/dashboards/{dashboard}/links", json=body, headers=headers)
    assert response.status_code == 400
    assert response.get_json()["details"]["field"] == field
