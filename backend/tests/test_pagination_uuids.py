"""`core/utils/pagination.py`: pagination uuids."""

from __future__ import annotations

import pytest

from src.core.http.errors import ValidationError
from src.core.utils.pagination import parse_uuid


def test_a_path_that_is_not_a_uuid_is_a_400_naming_the_field():
    """An arbitrary string in a UUID comparison is a 500 from PostgreSQL.

    `invalid input syntax for type uuid` is what the database says, and it
    surfaces as a server error for what is plainly a client one — which also
    means the correlation id points a reader at nothing they can fix.
    """
    with pytest.raises(ValidationError) as raised:
        parse_uuid("not-a-uuid", field="search_id")
    assert raised.value.details == {"search_id": "not-a-uuid"}
    assert "search_id" in str(raised.value)

    for value in (None, "", "1", "11111111-1111-1111-1111-11111111111"):
        with pytest.raises(ValidationError):
            parse_uuid(value, field="id")


def test_a_uuid_comes_back_as_one_however_it_was_written():
    from uuid import UUID

    wanted = UUID("11111111-1111-1111-1111-111111111111")
    assert parse_uuid("11111111-1111-1111-1111-111111111111") == wanted
    # Braced and unhyphenated spellings are the same identifier, and a link
    # somebody hand-assembled is not a reason to refuse the record.
    assert parse_uuid("11111111111111111111111111111111") == wanted
    assert parse_uuid("{11111111-1111-1111-1111-111111111111}") == wanted
