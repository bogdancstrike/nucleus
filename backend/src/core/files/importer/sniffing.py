"""Guessing a file's dialect: delimiter, quoting and the header row."""

from __future__ import annotations

import csv

from src.core.http.errors import ValidationError
from src.core.files.importer.sheets import Dialect


#: Separators worth trying, in the order they are worth trying them.
#:
#: Comma first because it is the format's name; semicolon second because
#: Excel writes it for most of Europe and it is the commonest reason a
#: hand-rolled import reads a file as a single column. Tab and pipe because
#: they are what somebody reaches for when their data contains both.
DELIMITERS = (",", ";", "\t", "|")


def sniff(text: str) -> Dialect:
    """Which separator this file uses.

    Chosen by consistency rather than by frequency: a description containing
    six commas makes the comma the most *common* character on the line and the
    wrong answer. The separator that gives every line the same number of
    fields — and more than one field — is the one that is actually structuring
    the file.
    """
    header = _first_line(text)
    if not header:
        raise ValidationError("That file has no rows in it.")

    lines = [line for line in text.splitlines()[:20] if line.strip()]
    best: Dialect | None = None

    for delimiter in DELIMITERS:
        widths = [len(next(csv.reader([line], delimiter=delimiter), [])) for line in lines]
        if not widths or widths[0] < 2:
            continue
        consistent = len(set(widths)) == 1
        candidate = Dialect(
            delimiter=delimiter,
            columns=widths[0],
            consistent=consistent,
            note=(
                f"Read as {name_of(delimiter)}-separated, {widths[0]} columns."
                if consistent
                else f"Read as {name_of(delimiter)}-separated, but the rows disagree "
                f"about how many columns there are."
            ),
        )
        # A consistent read always beats an inconsistent one; between two
        # consistent reads, more columns means the separator is doing more of
        # the structuring.
        if best is None or (candidate.consistent, candidate.columns) > (
            best.consistent,
            best.columns,
        ):
            best = candidate

    if best is None:
        # One column under every separator. Legitimate — a single-column file
        # is a list — and worth saying rather than guessing at.
        return Dialect(
            delimiter=",",
            columns=1,
            consistent=True,
            note="Only one column found. If this file uses a separator, it is not one "
            "this reads: " + ", ".join(name_of(item) for item in DELIMITERS) + ".",
        )
    return best


def name_of(delimiter: str) -> str:
    """What to call a separator in a sentence a person reads."""
    return {",": "comma", ";": "semicolon", "\t": "tab", "|": "pipe"}.get(
        delimiter, repr(delimiter)
    )


def _first_line(text: str) -> str:
    for line in text.splitlines():
        if line.strip():
            return line
    return ""
