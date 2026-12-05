"""Loading a spreadsheet somebody exported from something else (§29): imports reading columns."""

from __future__ import annotations

import pytest

from src.core.files import importer
from tests.patching import patch_package


def test_the_separator_is_found_rather_than_assumed():
    # Excel follows the locale, so half the spreadsheets in Europe are
    # semicolon-separated. A parser that assumed a comma would read one of
    # those as a single column whose name is the whole header line.
    sheet = importer.read("code;name;country\nC-1;Ada;RO\n")
    assert sheet.dialect.delimiter == ";"
    assert sheet.dialect.consistent is True
    assert [column.name for column in sheet.columns] == ["code", "name", "country"]


def test_a_comma_inside_a_value_does_not_win_the_vote():
    # The comma is the most *frequent* character on this line and the wrong
    # answer: consistency is what identifies the separator, not frequency.
    text = 'name;notes\nAda;"one, two, three"\nOtto;"four, five, six"\n'
    assert importer.sniff(text).delimiter == ";"


def test_a_byte_order_mark_is_not_part_of_the_first_column_name():
    # Excel writes one. Without this the first header is `﻿code`, matches
    # nothing, and presents as "the first column cannot be mapped" on every
    # file a Windows user produces.
    sheet = importer.read("﻿code,name\nC-1,Ada\n")
    assert sheet.columns[0].name == "code"


def test_a_trailing_newline_is_not_a_row_of_empty_fields():
    sheet = importer.read("code,name\nC-1,Ada\n\n")
    assert sheet.total == 1
    assert sheet.blank == 1


def test_a_ragged_line_is_reported_and_the_import_carries_on():
    # An unescaped separator inside a description is the usual cause, and
    # aborting the file means nobody finds out which line it was.
    sheet = importer.read("code,name\nC-1,Ada\nC-2,Otto,extra\nC-3,Ilse\n")
    assert sheet.total == 3
    assert [problem["line"] for problem in sheet.ragged] == [3]
    assert "3 values where the header has 2" in sheet.ragged[0]["message"]


def test_a_short_line_is_padded_rather_than_dropped():
    sheet = importer.read("code,name,country\nC-1,Ada\n")
    assert sheet.rows == [{"code": "C-1", "name": "Ada", "country": ""}]


def test_two_columns_with_one_name_stay_addressable():
    sheet = importer.read("name,name\nAda,Lovelace\n")
    assert [column.name for column in sheet.columns] == ["name", "name (2)"]


def test_an_unnamed_column_is_still_selectable():
    sheet = importer.read("code,,country\nC-1,x,RO\n")
    assert [column.name for column in sheet.columns] == ["code", "Column 2", "country"]


def test_a_column_carries_samples_so_two_can_be_told_apart():
    sheet = importer.read("a,b\nfirst,1\nsecond,2\nthird,3\nfourth,4\n")
    # Three, because a person needs enough to recognise the column and not a
    # copy of it.
    assert sheet.columns[0].samples == ("first", "second", "third")


def test_a_file_over_the_row_cap_is_refused_with_the_number(monkeypatch):
    from src.core.http.errors import ValidationError

    patch_package(monkeypatch, importer, "MAX_ROWS", 2)
    text = "code\n" + "".join(f"C-{index}\n" for index in range(5))
    with pytest.raises(ValidationError) as refusal:
        importer.read(text)
    # Refused before anything is staged: accepting it and failing at the
    # execute would have cost somebody the mapping step for nothing.
    assert refusal.value.details["maximum"] == 2


def test_an_empty_file_says_so():
    from src.core.http.errors import ValidationError

    with pytest.raises(ValidationError, match="no rows"):
        importer.read("\n\n")


def test_a_column_name_matches_a_field_however_it_is_spelled():
    columns = importer.read("Account Manager,DUE-DATE,e mail\nx,y,z\n").columns
    mapping = importer.suggest(
        columns,
        {"account_manager_id": "Account manager", "due_date": "Due date", "email": "Email"},
    )
    # Normalised on both sides, and a foreign key's `_id` suffix is not
    # something the file's author had any reason to write.
    assert mapping == {
        "Account Manager": "account_manager_id",
        "DUE-DATE": "due_date",
        "e mail": "email",
    }


def test_a_field_is_only_suggested_once():
    columns = importer.read("email,e-mail\na,b\n").columns
    mapping = importer.suggest(columns, {"email": "Email"})
    # Two columns onto one field would make the second silently win, which is
    # the kind of thing nobody sees until the records are wrong.
    assert list(mapping.values()) == ["email"]


def test_a_column_that_matches_nothing_is_left_unmapped():
    columns = importer.read("legacy_ref,name\nx,y\n").columns
    mapping = importer.suggest(columns, {"name": "Name"})
    assert "legacy_ref" not in mapping
