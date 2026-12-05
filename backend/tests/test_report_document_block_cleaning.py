"""Cleaning a report document's blocks: one cleaner per kind, and no 500 on a bad number."""

from __future__ import annotations

from tests.personas import principal

from src.services.analytics.report_documents.block_cleaners import CLEANERS
from src.services.analytics.report_documents.validation import _blocks
from src.services.analytics.report_documents.vocabulary import BLOCK_KINDS


def test_every_block_kind_has_a_cleaner_and_no_cleaner_is_orphaned():
    # A kind with no cleaner was a KeyError (a 500) the first time a document
    # used it; a cleaner with no kind is dead code the vocabulary refuses.
    assert set(CLEANERS) == set(BLOCK_KINDS)


def test_a_level_or_limit_that_is_not_a_number_falls_back_instead_of_failing(app):
    admin = principal(app, "admin")
    cleaned = _blocks(
        [
            {"kind": "heading", "text": "Title", "level": "two"},
            {"kind": "TABLE", "limit": "many"},
            {"kind": "TABLE", "limit": 0},
            {"kind": "TABLE", "limit": 10_000},
            {"kind": "DIVIDER", "text": "ignored"},
        ],
        principal=admin,
    )
    heading, words, zero, huge, divider = cleaned
    assert heading["level"] == 2 and heading["kind"] == "HEADING"
    assert words["limit"] == zero["limit"] and words["limit"] > 0
    assert huge["limit"] < 10_000
    assert divider == {"id": "b5", "kind": "DIVIDER"}
