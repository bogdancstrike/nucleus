"""Report documents — a composed page, exported as PDF or DOCX (§28). — the API — report documents api."""

from __future__ import annotations

import pytest

from tests.report_documents_support import DOCUMENTS, _authenticate, _erase, document  # noqa: F401


def test_documents_need_a_bearer_token(client):
    assert client.get(DOCUMENTS).status_code == 401
    assert client.post(DOCUMENTS, json={"name": "x"}).status_code == 401


@pytest.mark.database
def test_a_new_document_arrives_holding_something(document):
    """A builder that opens on nothing makes somebody guess what a block is."""
    kinds = [block["kind"] for block in document["blocks"]]
    assert kinds == ["HEADING", "TEXT"]
    assert document["page"]["size"] == "A4"
    assert document["page"]["footer"] == "Confidential"
    # Defaults are filled in rather than left absent, so a renderer never guesses.
    assert document["page"]["page_numbers"] is True
    assert document["page"]["margin_mm"] == 20


@pytest.mark.database
def test_the_paper_is_clamped_rather_than_refused(client, monkeypatch, document):
    """Every value here has a sane neighbour; a dragged slider is not a 400."""
    headers = _authenticate(monkeypatch)
    response = client.put(
        f"{DOCUMENTS}/{document['id']}",
        json={"page": {"size": "FOOLSCAP", "orientation": "sideways",
                       "margin_mm": 400, "accent": "puce"}},
        headers=headers,
    )
    assert response.status_code == 200, response.get_json()
    page = response.get_json()["page"]
    assert page["size"] == "A4"
    assert page["orientation"] == "portrait"
    assert page["margin_mm"] == 50
    assert page["accent"] == "#5b5bd6"


@pytest.mark.database
def test_a_block_kind_the_renderer_cannot_draw_is_refused(client, monkeypatch, document):
    """A block with no renderer would vanish from the export in silence."""
    headers = _authenticate(monkeypatch)
    response = client.put(
        f"{DOCUMENTS}/{document['id']}",
        json={"blocks": [{"id": "b1", "kind": "VIDEO"}]},
        headers=headers,
    )
    assert response.status_code == 400, response.get_json()
    assert "VIDEO" in str(response.get_json())


@pytest.mark.database
def test_rendering_answers_with_a_pdf(client, monkeypatch, document):
    headers = _authenticate(monkeypatch)
    response = client.post(
        f"{DOCUMENTS}/{document['id']}/render", json={"format": "pdf"}, headers=headers
    )
    assert response.status_code == 200, response.get_data()[:200]
    assert response.mimetype == "application/pdf"
    assert response.data.startswith(b"%PDF")
    assert "quarterly-review.pdf" in response.headers["Content-Disposition"]


@pytest.mark.database
def test_rendering_answers_with_a_docx(client, monkeypatch, document):
    headers = _authenticate(monkeypatch)
    response = client.post(
        f"{DOCUMENTS}/{document['id']}/render", json={"format": "docx"}, headers=headers
    )
    assert response.status_code == 200
    # A DOCX is a zip container, whatever else it is.
    assert response.data[:2] == b"PK"


@pytest.mark.database
def test_a_format_the_platform_does_not_write_is_refused(client, monkeypatch, document):
    headers = _authenticate(monkeypatch)
    response = client.post(
        f"{DOCUMENTS}/{document['id']}/render", json={"format": "pages"}, headers=headers
    )
    assert response.status_code == 400
    assert "pages" in str(response.get_json())


@pytest.mark.database
def test_a_copy_is_private_and_named_apart(client, monkeypatch, document):
    """A copy that takes the original's name is the one somebody edits by mistake."""
    headers = _authenticate(monkeypatch)
    response = client.post(f"{DOCUMENTS}/{document['id']}/duplicate", headers=headers)
    assert response.status_code == 201, response.get_json()
    copy = response.get_json()
    try:
        assert copy["name"] == "Quarterly review (2)"
        assert copy["scope"] == "PRIVATE"
        assert copy["members"] == []
        assert [block["kind"] for block in copy["blocks"]] == ["HEADING", "TEXT"]
    finally:
        _erase(copy["id"])
