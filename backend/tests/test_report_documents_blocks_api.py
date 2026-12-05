"""Report documents: report documents blocks api."""

from __future__ import annotations

import pytest

from tests.report_documents_support import DOCUMENTS, _PIXEL, _authenticate, _erase  # noqa: F401


@pytest.mark.database
def test_a_chart_block_asking_for_numbers_alone_gets_no_picture(client, monkeypatch):
    """`show` decides, and the file has to agree with the preview.

    The browser captures a PNG for every chart on screen and posts the lot, so
    an image arrives for a block whose reader asked to see the numbers instead.
    Drawing it anyway would mean the export quietly contained something the
    page did not — and the one promise this feature makes is that it does not.

    Read out of the DOCX rather than the PDF because a DOCX is a zip: an
    embedded picture is a file under `word/media/`, so "did the image make it
    in" is a question the container answers without parsing a page.
    """
    import zipfile
    from io import BytesIO

    headers = _authenticate(monkeypatch)
    created = client.post(DOCUMENTS, json={"name": "Numbers"}, headers=headers).get_json()

    def media(response) -> list[str]:
        with zipfile.ZipFile(BytesIO(response.data)) as archive:
            return [name for name in archive.namelist() if name.startswith("word/media/")]

    try:
        block = {"id": "b1", "kind": "CHART", "entity": "order", "dimension": "channel"}

        def export(show: str):
            saved = client.put(
                f"{DOCUMENTS}/{created['id']}",
                json={"blocks": [{**block, "show": show}]},
                headers=headers,
            )
            assert saved.status_code == 200, saved.get_json()
            return client.post(
                f"{DOCUMENTS}/{created['id']}/render",
                json={"format": "docx", "images": {"b1": _PIXEL}},
                headers=headers,
            )

        # The same captured picture, posted with both — and only the block that
        # asked for a chart carries it.
        drawn = export("chart")
        assert drawn.status_code == 200, drawn.data[:200]
        assert media(drawn), "a chart block was given an image and drew nothing"

        counted = export("table")
        assert counted.status_code == 200, counted.data[:200]
        assert media(counted) == []
    finally:
        _erase(created["id"])
